const nl = String.fromCharCode(10),
  tab = String.fromCharCode(9);
// A single dash represents a missing optional entry. Preserve that exact
// sentinel, while still escaping formula-like strings including "-1+2".
function labCSV(rows) {
  function encode(value) {
    if (typeof value === "number") return String(+value.toPrecision(15)).replace(".", ",");
    const text = String(value);
    const protectedText = text === "-" ? text : text.replace(/^\s*[=+@-]/, "'$&");
    return '"' + protectedText.replaceAll('"', '""') + '"';
  }
  return rows.map((row) => row.map(encode).join(";")).join(nl);
}
const splitCSV = (s, singleColumn = false) => {
  const lines = s
    .trim()
    .replaceAll(String.fromCharCode(13), "")
    .split(nl)
    .filter((l) => l.trim());
  if (!lines.length || lines.length > 1001)
    throw Error("Gunakan maksimal 1.000 baris pengukuran dan satu baris judul.");
  const sep = [tab, ";", ","].find((x) => lines[0].includes(x));
  if (singleColumn) return lines.map((x) => [x.trim().replace(/^"|"$/g, "")]);
  if (!sep) throw Error("Pisahkan kolom dengan tab, titik koma, atau koma.");
  const parsed = lines.map((line) => {
    let row = [],
      field = "",
      quoted = false;
    for (let j = 0; j < line.length; j++) {
      let ch = line[j];
      if (ch === '"') {
        if (quoted && line[j + 1] === '"') {
          field += '"';
          j++;
        } else quoted = !quoted;
      } else if (ch === sep && !quoted) {
        row.push(field.trim());
        field = "";
      } else field += ch;
    }
    if (quoted) throw Error("Tanda kutip tidak berpasangan.");
    row.push(field.trim());
    return row;
  });
  if (parsed.some((r) => r.length !== parsed[0].length))
    throw Error("Jumlah kolom berbeda antarbaris. Periksa pemisah desimal dan kolom.");
  return parsed;
};
async function readBook(file) {
  const buf = await file.arrayBuffer(),
    dv = new DataView(buf);
  const u16 = (i) => dv.getUint16(i, true),
    u32 = (i) => dv.getUint32(i, true),
    dec = new TextDecoder();
  let i = buf.byteLength - 22,
    files = new Map();
  while (i >= 0 && u32(i) !== 0x06054b50) i--;
  if (i < 0 || u16(i + 10) > 400)
    throw Error("Gunakan berkas XLSX sederhana atau salin tabel dari Excel.");
  let off = u32(i + 16);
  for (let j = 0; j < u16(i + 10); j++) {
    if (u32(off) !== 0x02014b50) throw Error("Struktur XLSX tidak didukung.");
    const len = u16(off + 28),
      name = dec.decode(buf.slice(off + 46, off + 46 + len));
    files.set(name, { offset: u32(off + 42), method: u16(off + 10), size: u32(off + 20) });
    off += 46 + len + u16(off + 30) + u16(off + 32);
  }
  const read = async (name) => {
    const entry = files.get(name);
    if (!entry) throw Error("Lembar kerja tidak ditemukan. Coba simpan sebagai CSV.");
    const { offset: o, method, size } = entry;
    const start = o + 30 + u16(o + 26) + u16(o + 28);
    let stream = new Blob([buf.slice(start, start + size)]).stream();
    if (method === 8) stream = stream.pipeThrough(new DecompressionStream("deflate-raw"));
    else if (method !== 0) throw Error("Kompresi berkas tidak didukung.");
    const reader = stream.getReader();
    let total = 0,
      chunks = [];
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      total += value.length;
      if (total > 4500000) {
        await reader.cancel();
        throw Error("Lembar terlalu besar. Pilih data lalu tempel dari Excel.");
      }
      chunks.push(value);
    }
    const raw = await new Blob(chunks).text();
    if (raw.includes("<!DOCTYPE")) throw Error("Format tidak didukung.");
    const doc = new DOMParser().parseFromString(raw, "application/xml");
    if (doc.querySelector("parsererror")) throw Error("Berkas tidak dapat dibaca.");
    return doc;
  };
  const all = (x, t) => Array.from(x.getElementsByTagNameNS("*", t));
  const book = await read("xl/workbook.xml"),
    rel = await read("xl/_rels/workbook.xml.rels");
  const refs = new Map(
    all(rel, "Relationship").map((e) => [e.getAttribute("Id"), e.getAttribute("Target")]),
  );
  const sheets = all(book, "sheet")
    .filter((x) => !["hidden", "veryHidden"].includes(x.getAttribute("state")))
    .map((x) => ({
      label: x.getAttribute("name"),
      file: refs.get(x.getAttribute("r:id")) || "",
    }))
    .filter((x) => x.file.includes("worksheets/"));
  if (!sheets.length) throw Error("Tidak ada lembar yang didukung.");
  const ss = files.has("xl/sharedStrings.xml")
    ? all(await read("xl/sharedStrings.xml"), "si").map((e) => e.textContent)
    : [];
  return {
    sheets,
    async load(i) {
      const f = sheets[i].file,
        doc = await read(f.startsWith("/") ? f.slice(1) : "xl/" + f);
      let rows = [];
      for (const row of all(doc, "row")) {
        const rec = [];
        let present = false;
        for (const cell of all(row, "c")) {
          const addr = cell.getAttribute("r") || "",
            type = cell.getAttribute("t"),
            str = all(cell, "v")[0]?.textContent || "";
          const col =
            Array.from(addr.replace(/[0-9]/g, "")).reduce(
              (a, c) => a * 26 + c.charCodeAt(0) - 64,
              0,
            ) - 1;
          if (col >= 50 || col < 0) throw Error("Gunakan tabel dengan maksimal 50 kolom.");
          const v =
            type === "s"
              ? ss[Number(str)] || ""
              : type === "inlineStr"
                ? all(cell, "is")[0]?.textContent || ""
                : str;
          if (v.trim()) present = true;
          rec[col] = v.trim().slice(0, 100);
        }
        if (present) rows.push(Array.from(rec, (x) => x || ""));
      }
      return rows;
    },
  };
}

export { labCSV, splitCSV, readBook };
// Column headers can declare source units. Never silently reinterpret a
// gold assay as a percent, or a wet sample as a dry mass balance.
function headerUnit(label, choices) {
  const tokens = String(label)
    .replaceAll("μ", "µ")
    .replace(/\bg\s*\/\s*t\b/gi, "g/t")
    .replace(/\bmg\s*\/\s*kg\b/gi, "g/t")
    .replace(/\bum\b/gi, "µm")
    .split(/[^a-zA-Zµ%/]+/);
  return choices.find((u) => tokens.includes(u)) || "";
}
function gradeImportError(headers, element, massUnit, gradeUnit) {
  if (!massUnit || !gradeUnit) return "Konfirmasi satuan massa dan kadar sebelum mengimpor.";
  if (headers.some((x) => /\b(wet|basah|wmt)\b/i.test(x)))
    return "Gunakan massa kering untuk kedua aliran.";
  if (headers.some((x) => /\b(Au|emas|gold)\b/i.test(x)) && element !== "Au")
    return "Buka proyek neraca emas untuk data Au.";
  if (headers.some((x) => /\b(Cu|tembaga|copper)\b/i.test(x)) && element !== "Cu")
    return "Buka proyek neraca tembaga untuk data Cu.";
  const expected = [
    headerUnit(headers[1], ["kg", "g", "t"]),
    headerUnit(headers[2], ["g/t", "%"]),
  ];
  if (expected.some((u, i) => u && u !== [massUnit, gradeUnit][i]))
    return "Satuan asal berbeda dari judul kolom. Periksa pemetaan.";
  return "";
}
export { headerUnit, gradeImportError };
