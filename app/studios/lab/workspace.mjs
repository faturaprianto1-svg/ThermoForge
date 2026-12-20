export default function mount({ parentElement, data }) {
  const root = parentElement.querySelector("#lab-tf"),
    Q = (s) => root.querySelector(s),
    A = (s) => Array.from(root.querySelectorAll(s)),
    page = Q("#lab-page"),
    dlg = Q("#lab-dialog");
  // A Streamlit rerun (for example a theme switch) can reuse the same shadow
  // root. Retire old handlers before binding the new render, keeping local edits.
  const previous = root.labWorkspace;
  const resume = previous?.account === data.account ? previous.state() : null;
  previous?.dispose();
  const img = data.images;
  const key = "thermoforge:lab:v1:" + data.account;
  let db = { projects: [], dark: data.dark },
    canSave = true,
    selected = "sieve";
  function validPhoto(photo) {
    return (
      photo &&
      typeof photo.name === "string" &&
      photo.name.length <= 120 &&
      typeof photo.src === "string" &&
      photo.src.length < 1350000 &&
      /^data:image\/(?:png|jpeg);base64,[A-Za-z0-9+/]+=*$/.test(photo.src)
    );
  }
  function storedProject(p) {
    return (
      p &&
      typeof p.k === "string" &&
      Object.hasOwn(projectModels, p.k) &&
      p.k !== "gold" &&
      (!p.evidence || (p.k === "inspection" && validPhoto(p.evidence))) &&
      (!experiments[p.k] || p.modelVersion === 1) &&
      ["origin", "conditions", "unit", "rateModel", "elasticStart", "elasticEnd"].every(
        (k) => p[k] === undefined || typeof p[k] === "string",
      ) &&
      assayValid(p) &&
      bondValid(p.bond) &&
      (!p.bond || p.k === "sieve") &&
      (!p.imported ||
        (p.imported.version === 1 &&
          Array.isArray(p.imported.units) &&
          p.imported.units.length === projectModels[p.k].cols.length &&
          p.imported.units.every((u) => typeof u === "string"))) &&
      typeof p.id === "string" &&
      /^[0-9a-f]{32}$/.test(p.id) &&
      Array.isArray(p.rows) &&
      p.rows.length <= 1000 &&
      p.rows.every(
        (r) =>
          Array.isArray(r) &&
          r.length === projectModels[p.k].cols.length &&
          r.every((cell) => ["string", "number"].includes(typeof cell)),
      ) &&
      Array.isArray(p.params) &&
      p.params.length === projectModels[p.k].params.length &&
      p.params.every((cell) => ["string", "number"].includes(typeof cell)) &&
      Number.isInteger(p.step) &&
      steps[p.step] &&
      Number.isInteger(p.metric) &&
      p.metric >= 0 &&
      p.metric < 3 &&
      ["name", "code", "date", "course", "note", "why", "source"].every(
        (k) => typeof p[k] === "string",
      ) &&
      paramsOk(p) &&
      (p.step < 3 || check(p).ok) &&
      (!p.snapshot ||
        (!p.snapshot.snapshot &&
          compatible(p, p.snapshot) &&
          storedProject(p.snapshot) &&
          check(p.snapshot).ok))
    );
  }
  try {
    const saved = JSON.parse(localStorage.getItem(key) || "[]");
    db.projects = saved.filter(storedProject);
  } catch {
    canSave = false;
  }
  const icons = {
    home: "M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z",
    folder:
      "M3 19V5a1 1 0 0 1 1-1h6l2 3h8a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1ZM3 10h18",
    grid: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    help: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 4 2.83q-1 .3-1 2.17 M12 17v.15",
    sun: "M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5",
    moon: "M20.8 13.2A9 9 0 0 1 10.8 3a9 9 0 1 0 10 10.2Z",
    next: "M4 12h16m-7-7 7 7-7 7",
    back: "M20 12H4m7 7-7-7 7-7",
    corner: "M5 19 19 5M6 5h13v13",
    right: "M9 5l7 7-7 7",
    plus: "M12 5v14M5 12h14",
    close: "M6 6l12 12M6 18 18 6",
    flask: "M9 3h6M10 3v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8",
    ok: "m5 12 4 4L19 6",
    check: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0m-14 0 3 3 6-6",
    upload: "M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5",
    download: "M12 3v13m-5-5 5 5 5-5M4 16v4h16v-4",
    save: "M4 3h13l4 4v14H3V3zM8 3v6h8V3M7 21v-7h10v7",
    copy: "M9 8h11v13H9zM5 16H3V3h12v2",
    bin: "M3 6h18M6 6l1 15h10l1-15M9 6V3h6v3M10 10v7M14 10v7",
    warn: "M10 4Q12 1 14 4L22 19Q23 21 20 21H4Q1 21 2 19zM12 10v4m0 3v.2",
    monitor: "M3 4h18v13H3zM12 17v3M8 20h8",
    search: "M17 10A7 7 0 1 1 3 10a7 7 0 1 1 14 0m-2 5 6 6",
    more: "M5 12h.5m6.5 0h.5m6.5 0h.5",
    book: "M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14",
    chart: "M3 3v18h18M7 15l4-5 4 2 6-8",
    file: "M5 3h10l4 4v14H5zM14 3v6h5M9 13h6M9 17h5",
    edit: "M4 16 17 3l4 4L8 20l-5 1zM14 6l4 4",
    play: "M8 5l11 7-11 7z",
    scale: "M4 5h16M12 3v18M7 21h10M6 5 2 14q4 4 8 0L6 5m12 0-4 9q4 4 8 0z",
  };
  const ic = (n, w = 17) =>
    `<svg class="icon" width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${n === "more" ? 3.4 : 1.8}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[n]}"/></svg>`;
  const logo = `<span class="mark"><img width="36" height="36" src="data:image/webp;base64,${img.logo}" alt=""><span>ThermoForge <i>Lab</i></span></span>`;
  const esc = (x) =>
    String(x ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  const btn = (a, label, i = "", cl = "btn", after = "") =>
    `<button type="button" data-act="${a}" class="${cl}">${i ? ic(i) : ""}${label}${after ? ic(after) : ""}</button>`;
  const sq = (a, title, i, cl = "") =>
    `<button type="button" data-act="${a}" class="square ${cl}" title="${title}" aria-label="${title}">${ic(i, 18)}</button>`;
  const art = (k) => `<img class="art" alt="" src="data:image/webp;base64,${img[k]}">`;
  let view = data.entry?.view || "home",
    P = null,
    noticeTimer,
    importData = null,
    sourceSheet = null;
  const legacy = data.cloud ? db.projects : [];
  if (resume) {
    view = resume.view;
    P = resume.project;
    if (Object.hasOwn(instruments, resume.selected)) selected = resume.selected;
    db.projects = resume.projects;
    canSave = resume.canSave;
    if (dlg.open) dlg.close();
  }

  let search = resume?.search || {
      query: data.entry?.query || "",
      school: "",
      term: "",
      page: 0,
    },
    chosen = resume?.chosen ?? null;
  function courses() {
    const options = (values, selected) =>
      values
        .map(
          ([key, title]) =>
            `<option value="${key}" ${selected === key ? "selected" : ""}>${title}</option>`,
        )
        .join("");
    return `<div class="stack">
      <div class="between"><h1>Cari mata kuliah</h1>${btn("home", "Semua praktikum", "grid", "link")}</div>
      <div class="lookup">
        <label class="field">Nama, kode, atau topik<input id="tf-query" type="search" maxlength="100" value="${esc(search.query)}" placeholder="Flotasi, korosi, kalor, MG2115…"></label>
        <label class="field">Kampus<select id="tf-school">${options(
          [
            ["", "Semua kampus"],
            ["ITB", "ITB"],
            ["UPN", "UPN Yogyakarta"],
            ["ITS", "ITS"],
          ],
          search.school,
        )}</select></label>
        <label class="field">Semester<select id="tf-term">${options([["", "Semua"], ...Array.from({ length: 8 }, (_, i) => [String(i + 1), i + 1]), ["Pilihan", "Pilihan & jalur"]], search.term)}</select></label>
      </div>
      <div id="tf-courses" class="stack">${courseList()}</div>
      <details><summary>Asal kurikulum dan batas cakupan</summary><p>Setiap entri mewakili satu mata kuliah di satu kampus. Alat yang tersedia membantu tugas tertentu. Setiap latihan membahas sebagian tugas di mata kuliah tersebut.</p>
      ${Object.entries(data.catalog.campuses)
        .map(
          ([key, [name, year, link]]) =>
            `<p><a href="${link}" rel="noopener noreferrer" target="_blank">${key} · ${name} · ${year} ↗</a></p>`,
        )
        .join("")}</details></div>`;
  }
  function courseList() {
    const matches = findCourses(data.catalog, search.query, search.school, search.term),
      start = search.page * 6;
    if (!matches.length)
      return `<div class="course-empty"><h3 role="status">Belum ada yang cocok</h3>
        <p>Coba nama topik yang lebih singkat atau periksa kampus dan semester.</p>
        <div class="row">${btn("resetCourses", "Atur ulang pencarian", "", "btn")}
          ${btn("library", "Jelajahi modul lab", "grid", "link")}</div></div>`;
    const list = matches
      .slice(start, start + 6)
      .map(({ school, semester, code, name, topic, tools, index }) => {
        const [stage, title, now, next] = data.catalog.topics[topic];
        const future = /^R\d+$/.test(stage)
          ? ""
          : `<p class="small">${stage === "Di luar cakupan" ? "Di luar cakupan" : "Usulan · " + esc(stage)} · ${esc(next)}</p>`;
        return `<div class="course-match">
        <div><small>${school} · ${/^\d$/.test(semester) ? "Semester " : ""}${semester} · ${code}</small>
         <h3>${esc(name)}</h3><p>${esc(stage === "R1" ? title : now)}</p>${future}</div>
        <div class="row">${tools.map((k) => btn("course:" + index + "~" + k, k === "sieve" ? "Pengayakan & Bond" : instruments[k].name, "", "tool", "corner")).join("")}</div>
      </div>`;
      })
      .join("");
    return `<div class="between"><span role="status" class="muted">${start + 1}–${Math.min(matches.length, start + 6)} dari ${matches.length} entri</span>${btn("resetCourses", "Atur ulang", "", "link")}</div>
      <div class="course-list">${list}</div><div class="between">${start ? btn("prevCourses", "Sebelumnya", "back") : "<span></span>"}${matches.length > start + 6 ? btn("nextCourses", "Berikutnya", "", "btn", "next") : ""}</div>`;
  }
  function courseContext() {
    if (chosen === null) return "";
    const [school, , code, name] = data.catalog.rows[chosen];
    return `<div class="between context"><span>${school} · ${code} · <b>${esc(name)}</b></span>${btn("courses", "Ganti mata kuliah", "", "link")}</div>`;
  }
  function processGuide() {
    return `<details class="process"><summary>Dari bijih ke pengujian sifat</summary><ol>
     <li><b>Bijih</b> · Timbang sampel kering dan setiap fraksi ayakan.</li>
     <li><b>Penggerusan</b> · Pasangkan kurva umpan dan produk. Sertakan sumber indeks kerja Bond. ${btn("select:sieve", "Pengayakan", "", "link")}</li>
     <li><b>Konsentrat</b> · Ukur massa kering dan kadar tiap aliran. ${btn("select:gold", "Emas", "", "link")} · ${btn("select:grade", "Tembaga", "", "link")}</li>
     <li><b>Logam</b> · Gunakan kadar larutan dan endapan terukur. ${btn("select:leach", "Pelindian", "", "link")} · ${btn("select:electro", "Elektrolisis", "", "link")}</li>
     <li><b>Transformasi</b> · ${btn("select:phase", "Diagram fasa", "", "link")} · ${btn("select:heat", "Perlakuan panas", "", "link")} · ${btn("select:vickers", "Vickers", "", "link")}</li>
     <li><b>Sifat material</b> · Gunakan spesimen baru dengan dimensi, beban atau massa hilang terukur. ${btn("select:tensile", "Uji tarik", "", "link")} · ${btn("select:corrosion", "Korosi", "", "link")}</li>
     <li><b>Aliran pabrik</b> · Periksa setiap keluaran dan sumber energi sebelum menghitung biaya. ${btn("select:plant", "Neraca antarunit", "", "link")} · ${btn("select:furnace", "Tanur", "", "link")}</li>
     <li><b>Batas sistem</b> · Gunakan produk dan periode yang sama saat membandingkan rute. ${btn("select:footprint", "Jejak per ton", "", "link")} · ${btn("select:finance", "Arus kas", "", "link")}</li>
    </ol></details>`;
  }

  let syncClient;
  let statusText = "",
    retryable = false,
    loaded = !data.cloud;
  const store = (pid) => {
    if (data.cloud) {
      syncClient.edit(pid, db.projects.find((p) => p.id === pid) || null);
      return;
    }
    try {
      localStorage.setItem(key, JSON.stringify(db.projects));
      canSave = true;
    } catch {
      canSave = false;
      toast("Penyimpanan gagal. Ekspor hasil sebelum keluar dari Lab.");
    }
  };
  function toast(s) {
    let el = Q("#lab-toast");
    el.textContent = s;
    el.hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => (el.hidden = true), 3200);
  }
  function save() {
    if (!P || !paramsOk(P)) return;
    P.draft = false;
    const last = db.projects.find((t) => t.id === P.id);
    if (!last || JSON.stringify(P) !== JSON.stringify(last))
      P.editedAt = new Date().toISOString();
    if (
      data.cloud &&
      JSON.stringify(P) === JSON.stringify(db.projects.find((t) => t.id === P.id))
    ) {
      if (retryable) syncClient.sync();
      return;
    }
    db.projects = [clone(P), ...db.projects.filter((t) => t.id !== P.id)];
    store(P.id);
  }
  function popup(title, s) {
    dlg.innerHTML = `<div class="between modalHead"><h2 id="lab-modal-title">${title}</h2>${sq("dismiss", "Tutup", "close", "plain")}</div>${s}`;
    if (!dlg.open) dlg.showModal();
  }
  function navigate(v, backTop = true) {
    if (dlg.open) dlg.close();
    Q("#lab-toast").hidden = true;
    view = v;
    render();
    if (backTop) {
      root.scrollIntoView({ block: "start" });
    }
  }
  function linkCourse() {
    if (chosen !== null && view === "home") {
      const [campus, term, code, name] = data.catalog.rows[chosen];
      P.course = name;
      P.curriculum = { campus, year: data.catalog.campuses[campus][1], term, code, name };
    }
  }
  function start(k, quick = false) {
    P = make(k);
    linkCourse();
    if (quick) P.step = 3;
    navigate("work");
  }
  function openP(pid) {
    P = clone(db.projects.find((p) => p.id === pid));
    navigate("work");
  }
  const header = () =>
    `<header class="top"><div class="wrap"><button data-act="home" aria-label="Beranda ThermoForge Lab">${logo}</button><nav aria-label="Navigasi utama">${[
      ["home", "Beranda", "home"],
      ["projects", "Proyek saya", "folder"],
      ["library", "Modul lab", "grid"],
    ]
      .map(([v, l, i]) =>
        btn(
          v,
          l,
          i,
          "nav " + (v === view || (v === "projects" && view === "work") ? "active" : ""),
        ),
      )
      .join(
        "",
      )}</nav><div class="cluster push">${sq("help", "Panduan", "help", "plain muted")}</div></div></header>`;
  const syncText = () =>
    `<span role="status" data-sync="${retryable ? "error" : "ok"}">${esc(statusText)}</span>${retryable ? btn("retry", "Coba lagi", "", "link") : ""}`;
  const foot = () =>
    data.cloud
      ? `<div class="foot" id="tf-sync">${syncText()}</div>`
      : `<div class="foot">${ic("monitor", 15)} ${canSave ? "Data tersimpan lokal di browser ini. Ekspor hasil sebelum berpindah perangkat." : "Penyimpanan browser tidak tersedia. Ekspor hasil sebelum keluar dari Lab."}</div>`;
  const tag = (p) =>
    `<span class="tag ${p.step === 5 ? "success" : p.step === 2 ? "warning" : ""}">${p.step === 5 ? "Laporan" : steps[p.step]}</span>`;
  function projectList(arr) {
    return arr.length
      ? `<div class="project-list">${arr.map((p) => `<div class="project-row"><button class="project" data-act="open:${p.id}"><span class="name"><span class="tile">${art(instrument(p))}</span><span><b>${esc(p.name)}</b><small>${esc(p.code)} · ${esc(p.source)}</small></span></span><span class="type muted">${moduleFor(p).name}</span>${tag(p)}<span class="date muted">${new Date(p.date + "T12:00:00").toLocaleDateString("id-ID", { year: "numeric", month: "short", day: "numeric" })}</span>${ic("right", 16)}</button>${sq("more:" + p.id, "Opsi proyek", "more", "plain muted")}</div>`).join("")}</div>`
      : `<div class="panel end">Belum ada proyek yang sesuai.</div>`;
  }
  const families = {
    mineral: ["Pengolahan mineral", ["sieve", "gold", "grade"]],
    extraction: ["Ekstraksi", ["leach", "electro"]],
    materials: ["Material & korosi", ["phase", "heat", "vickers", "tensile", "corrosion"]],
    data: ["Data eksperimen", ["stats", "calibration", "kinetics", "arrhenius"]],
    process: ["Pabrik & tanur", ["plant", "furnace", "thermo", "coal"]],
    transport: ["Transport & kendali", ["flow", "thermal", "control", "compute"]],
    production: ["Manufaktur", ["casting", "forming", "welding", "coating"]],
    quality: ["Inspeksi & sampel", ["inspection", "fracture", "sampling", "mineralogy"]],
    impact: ["Lingkungan & biaya", ["footprint", "recycle", "finance", "safety"]],
    advanced: ["Paduan & serbuk", ["alloy", "critical", "powder", "scale"]],
    energy: ["Energi & listrik", ["battery", "engine", "resistivity", "magnetic"]],
    special: ["Material & mutu", ["composite", "ceramic", "creep", "xbar"]],
    records: ["Biometalurgi", ["water", "pitting", "fractions", "selectivity"]],
    service: ["Bahan & lingkungan", ["sharing", "wear", "diversity", "marine"]],
    basics: ["Hitungan teknik", ["convert", "calculus", "regression", "work"]],
    physical: ["Fisika & gambar", ["gas", "calorimetry", "drawing", "symbols"]],
    writing: ["Laporan & praktik", ["glossary", "references", "figures", "fieldbook"]],
  };
  function home() {
    const active = Object.keys(families).find((k) => families[k][1].includes(selected));
    const members = families[active][1];
    const recent = db.projects.filter((p) => !moduleFor(p).legacyOnly).slice(0, 3);
    const sample = make(selected),
      m = moduleFor(sample),
      result = calc(sample);
    return `<div class="between course-bar"><h1>Praktikum</h1>${btn("courses", "Cari mata kuliah", "search", "btn")}</div>${courseContext()}
    <label class="mobile-family field">Bidang praktikum<select id="tf-family">${Object.entries(
      families,
    )
      .map(
        ([key, [name]]) =>
          `<option value="${key}" ${key === active ? "selected" : ""}>${name}</option>`,
      )
      .join("")}</select></label>
    <div class="families" role="group" aria-label="Bidang praktikum">${Object.entries(families)
      .map(
        ([key, [name]]) =>
          `<button data-act="family:${key}" aria-pressed="${key === active}">${name}</button>`,
      )
      .join("")}</div>
    <div class="bench" style="--items:${members.length}">
 <div class="instruments" role="group" aria-label="Pilih modul">${members
   .map((k) => [k, instruments[k]])
   .map(
     ([k, v]) =>
       `<button data-act="select:${k}" aria-label="${v.name}" aria-pressed="${selected === k}">${art(k)}<span><b><span class="long-name">${v.name}</span><span class="abbr">${v.short || { sieve: "Ayakan", grade: "Cu", gold: "Au", tensile: "Tarik", corrosion: "Korosi" }[k]}</span></b><small>${v.cat}</small></span>${ic("right", 15)}</button>`,
   )
   .join("")}</div>
 <section class="specimen" aria-live="polite">
 <div class="instrument"><img alt="" src="data:image/webp;base64,${img[selected]}"></div>
 <div class="sample-copy">
 <div class="mono">Data contoh · ${sample.code}</div><h2>${m.title}</h2><p>${sample.name}</p><p class="small">${selected === "sieve" ? "Berapa energi penggerusan dari dua kurva ayakan?" : m.ask}</p>
 <button class="sample-preview" title="Lihat hasil" data-act="quick" aria-label="Buka hasil contoh ${m.name}">${m.metrics.map(([l, u], i) => `<span><small>${l}</small><b>${val(sample.k, result.vals[i], i)} <small>${esc(u || sample.unit || "")}</small></b></span>`).join("")}${ic("corner", 16)}</button>
 <div class="row">${btn("start:" + selected, "Mulai contoh", "", "btn accent", "next")}${btn("own:" + selected, "Data sendiri", "upload", "btn")}${templateButton(selected)}</div>${selected === "sieve" ? btn("bondExample", "Coba estimasi energi Bond", "scale", "link") : ""}
 </div></section>
 </div>
 ${processGuide()}<div class="between section-head"><h2>Proyek terbaru</h2>${btn("projects", "Lihat semua", "", "link", "next")}</div>
 ${recent.length ? projectList(recent) : "<p>Belum ada proyek teknik. Pilih modul lalu mulai dengan data contoh atau hasil pengukuranmu.</p>"}${foot()}`;
  }
  let moduleFilter = resume?.moduleFilter || { query: "", family: "" };
  function moduleFinder(compact = false) {
    const filter = compact ? { query: "", family: "" } : moduleFilter;
    const keys = Object.keys(instruments);
    const matches = findModules(data.catalog, instruments, filter.query, families[filter.family]?.[1]);
    return `<section class="module-finder" aria-label="Pencarian modul">
      <div class="module-controls">
        <label class="field">Cari modul
          <span class="search">${ic("search", 18)}<input type="search" data-find="query" maxlength="100"
            value="${esc(filter.query)}" placeholder="Nama, topik, atau kode mata kuliah"></span>
        </label>
        <label class="field">Bidang praktikum
          <select data-find="family"><option value="">Semua bidang</option>
            ${Object.entries(families).map(([key, [label]]) =>
              `<option value="${key}" ${filter.family === key ? "selected" : ""}>${esc(label)}</option>`
            ).join("")}
          </select>
        </label>
      </div>
      <div class="between module-summary">
        <span role="status">${moduleCount(matches.length)}</span>
        <button class="link" data-act="resetModules" ${filter.query || filter.family ? "" : "hidden"}>Atur ulang</button>
      </div>
      <div class="module-list">
        <p class="module-empty" ${matches.length ? "hidden" : ""}>Tidak ada modul yang cocok. Coba kata lain atau pilih semua bidang.</p>
        ${keys.map((k) => {
          const m = instruments[k];
          return `<div class="module-row" data-module="${k}" ${matches.includes(k) ? "" : "hidden"}>
            <button class="module-open" data-act="start:${k}" aria-label="Mulai contoh ${esc(m.name)}">
              ${art(k)}<span><b>${esc(m.name)}</b><small>${esc(m.desc)}</small></span>
              <span class="module-go">${compact ? "" : "Mulai contoh"}${ic("right", 15)}</span>
            </button>
            ${compact ? "" : `<div class="module-files">
              <details><summary>Kolom data</summary><p>${templateModel(k).cols.map(esc).join(" · ")}</p></details>
              ${templateButton(k)}
            </div>`}
          </div>`;
        }).join("")}
      </div>
    </section>`;
  }
  function templateModel(k) {
    if (k !== "convert") return projectModels[k];
    // Only the active worksheet should inherit its chosen source unit.
    return moduleFor(view === "work" && P?.k === k ? P : make(k));
  }
  function templateButton(k) {
    return `<button class="tool" data-act="template:${k}" aria-label="Unduh templat CSV ${esc(instruments[k].name)}">${ic("download", 16)}Templat CSV</button>`;
  }
  function moduleCount(count) {
    const total = Object.keys(instruments).length;
    return count === total ? `${total} modul` : `${count} dari ${total} modul`;
  }
  function filterModules(finder, reset = false) {
    const input = finder.querySelector('[data-find="query"]');
    const select = finder.querySelector('[data-find="family"]');
    if (reset) {
      input.value = select.value = "";
      input.focus({ preventScroll: true });
    }
    const query = input.value, family = select.value;
    if (!dlg.contains(finder)) moduleFilter = { query, family };
    const matches = new Set(findModules(data.catalog, instruments, query, families[family]?.[1]));
    for (const row of finder.querySelectorAll("[data-module]"))
      row.hidden = !matches.has(row.dataset.module);
    finder.querySelector('[role="status"]').textContent = moduleCount(matches.size);
    finder.querySelector('[data-act="resetModules"]').hidden = !query && !family;
    finder.querySelector(".module-empty").hidden = matches.size > 0;
    finder.querySelector(".module-list").scrollTop = 0;
  }
  function library() {
    return `<div class="between course-bar"><h1>Modul lab</h1>${btn("courses", "Cari mata kuliah", "search", "btn")}</div>
      ${moduleFinder()}`;
  }
  function projects() {
    return `<div class="between welcome"><div><h1>Proyek saya</h1><p>${db.projects.length} proyek ${data.cloud ? "di akun ini" : "di perangkat ini"}</p></div>${btn("new", "Proyek baru", "plus", "btn accent lg")}</div><div class="stack"><div class="row"><label class="search">${ic("search")}<input id="tf-search" placeholder="Cari nama proyek atau kode sampel" aria-label="Cari proyek"></label><div><select id="tf-filter" aria-label="Pilih modul"><option value="">Semua modul</option>${Object.entries(
      instruments,
    )
      .map(([k, m]) => `<option value="${k}">${m.name}</option>`)
      .join(
        "",
      )}</select></div></div><div id="tf-list">${projectList(db.projects)}</div></div>${foot()}`;
  }

  const field = (l, k, v, type = "text") =>
    `<label class="field">${l}<input data-k="${k}" value="${esc(v)}" maxlength="95" type="${type}" ${k.startsWith("param") ? 'inputmode="decimal"' : ""}></label>`;
  const note = (l, k, pl) =>
    `<label class="field">${l}<textarea data-k="${k}" maxlength="2400" placeholder="${pl}">${esc(P[k])}</textarea></label>`;
  const intro = (title, s) => `<div><h2>${title}</h2><p>${s}</p></div>`;
  const panel = (s, cls = "") => `<section class="panel stack ${cls}">${s}</section>`;
  const line = '<div class="rule"></div>';
  function showPhoto(p) {
    if (p.k !== "inspection" || !validPhoto(p.evidence)) return "";
    return `<figure class="ndt-photo"><img src="${p.evidence.src}" alt="Dokumentasi inspeksi pengguna"><figcaption>${esc(p.evidence.name)} · ${esc(p.context.record)}</figcaption></figure>`;
  }
  function inspectionField() {
    return `<label class="field">Foto inspeksi asli (opsional)<input type="file" id="tf-photo" accept="image/png,image/jpeg"></label>
     <p class="small">PNG atau JPEG hingga 1 MB, disimpan utuh bersama proyek. Gunakan foto yang boleh dibagikan dan periksa metadata lokasi.</p>
     ${P.evidence ? showPhoto(P) + btn("dropPhoto", "Lepas foto", "", "link") : ""}<div id="photo-error" role="alert" class="bad small"></div>`;
  }
  async function attachPhoto(input) {
    const file = input.files[0],
      owner = P;
    if (!file) return;
    try {
      if (!["image/jpeg", "image/png"].includes(file.type) || file.size > 1000000)
        throw Error();
      const reader = new FileReader();
      const src = await new Promise((resolve, reject) => {
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      });
      const photo = { name: file.name.slice(0, 120), src };
      if (!validPhoto(photo)) throw Error();
      const im = new Image();
      im.src = src;
      await im.decode();
      if (owner !== P || !input.isConnected) return;
      P.evidence = photo;
      save();
      render();
    } catch {
      if (input.isConnected)
        Q("#photo-error").textContent = "Gunakan PNG atau JPEG valid hingga 1 MB.";
    }
  }
  function methodSources(p) {
    const release = specialtyCatalog[p.k] ? "R4" : moduleFor(p).release;
    if (release) {
      const url =
        `https://github.com/faturaprianto1-svg/ThermoForge/blob/main/docs/lab-${release.toLowerCase()}.md#${p.k}`;
      return `<p class="small"><a href="${url}" target="_blank" rel="noopener noreferrer">${release === "R7" ? "Panduan dan contoh" : "Rujukan dan contoh hitungan"} ↗</a></p>`;
    }
    if (!["furnace", "thermo"].includes(p.k)) return "";
    const ids = [
      ["CO", "630080"],
      ["CO₂", "124389"],
      ["O₂", "7782447"],
      ["H₂", "1333740"],
      ["H₂O", "7732185"],
    ];
    return `<p class="small">NIST Chemistry WebBook · ${ids
      .slice(0, p.k === "thermo" ? 5 : 3)
      .map(
        ([gas, cas]) =>
          `<a href="https://webbook.nist.gov/cgi/cbook.cgi?ID=C${cas}&amp;Units=SI&amp;Mask=1#Thermo-Gas" target="_blank" rel="noopener noreferrer">${gas} ↗</a>`,
      )
      .join(" · ")}</p>`;
  }
  function setup() {
    const m = moduleFor(P);
    return `<div class="split">${panel(
      intro("Identitas praktikum", "Lengkapi informasi yang akan muncul di laporan.") +
        (P.k === "fieldbook" || commonCatalog[P.k] ? '<p class="callout warn">Gunakan alias dan data yang diizinkan saja. Identitas, catatan dan tabel tersimpan bersama proyek. Hapus informasi pribadi dan rahasia industri sebelum mengisi.</p>' : "") +
        field("Nama proyek", "name", P.name) +
        `<div class="grid">${field(m.textCols ? "Kode dokumen" : "Kode sampel", "code", P.code)}${field(m.textCols ? "Tanggal catatan" : "Tanggal pengujian", "date", P.date, "date")}</div>` +
        field("Mata kuliah", "course", P.course) +
        field(
          P.k === "phase"
            ? "Sumber diagram dan garis ikat (wajib)"
            : "Referensi data (opsional)",
          "origin",
          P.origin || "",
        ) +
        (m.fields || [])
          .map(([key, label, , , options]) =>
            options ? `<label class="field">${label}<select data-k="ctx-${key}">${options.map(v=>`<option ${P.context?.[key] === v ? "selected" : ""}>${esc(v)}</option>`).join("")}</select></label>`
              : field(label + " (wajib)", "ctx-" + key, P.context?.[key] || ""),
          )
          .join("") +
        (P.k === "inspection" ? inspectionField() : "") +
        methodSources(P) +
        (P.k === "stats"
          ? field("Satuan pengukuran", "unit", P.unit || "")
          : P.k === "arrhenius"
            ? field("Model laju untuk seluruh suhu", "rateModel", P.rateModel || "")
            : P.k === "corrosion"
              ? field(
                  "Bahan, media dasar dan suhu untuk perbandingan",
                  "conditions",
                  P.conditions || "",
                )
              : "") +
        (P.k === "grade"
          ? `<div class="callout">${isGold(P) ? "Au · g/t" : P.assay ? "Cu · % massa" : "Unsur tidak tercatat · % massa"} · Gunakan massa kering untuk semua aliran.</div>`
          : "") +
        (m.params.length
          ? line +
            `<h3>Parameter pengujian</h3><div class="grid">${m.params.map(([n], i) => field(n, "param" + i, P.params[i])).join("")}</div>`
          : "") +
        '<div class="small bad" role="alert" id="tf-field-err" hidden></div>',
    )}
 ${panel(`<div class="between"><div class="mono">Modul aktif</div>${btn("new", "Ganti modul", "", "link")}</div><div class="row">${art(instrument(P))}<h2>${m.name}</h2></div><p>${m.desc}</p>${line}<b>Sumber data</b><div class="seg">${btn("example", "Data contoh", "", "" + (P.source.startsWith("Data contoh") ? "on" : ""))}${btn("empty", "Data sendiri", "", P.source.startsWith("Data contoh") ? "" : "on")}</div><p class="small">${P.source.startsWith("Data contoh") ? "Data simulasi sudah disiapkan. Kamu bisa mengubahnya di langkah berikutnya." : "Masukkan data di tabel, tempel dari spreadsheet, atau unggah Excel atau CSV pada langkah berikutnya."}</p>`)}
 </div>`;
  }
  function fieldEntryAllowed(value, col) {
    return col === 4
      ? !value || value === "-" || /^[a-f0-9]{1,64}$/i.test(value)
      : isSafeEntry(value);
  }
  function evidencePicker() {
    return panel(`<h3>Hubungkan bukti lokal</h3>
      <p class="small">Isi tabel dengan alias. Catatan dan sidik berkas akan disimpan bersama proyek. Isi dan nama berkas bukti tetap di perangkat. Periksa sendiri izin dan identitas sebelum menyimpan.</p>
      <label class="field">Baris pengamatan<select id="tf-observation">${P.rows.map((_, i) => `<option value="${i}">Baris ${i + 1}</option>`).join("")}</select></label>
      <label class="check"><input id="tf-consent" type="checkbox">Saya boleh mencatat sidik berkas ini.</label>
      <label class="field">Pilih bukti atau cocokkan kembali · maks. 10 MB<input id="tf-proof" type="file" disabled></label>
      <p role="status" class="small" id="tf-proof-status">Isi Bukti dengan tanda minus untuk melepas tautan.</p>`);
  }
  async function fingerprint(input) {
    const file = input.files[0],
      box = Q("#tf-consent"),
      status = Q("#tf-proof-status");
    if (!file || !box.checked || P.k !== "fieldbook") return;
    const i = Number(Q("#tf-observation").value),
      row = P.rows[i];
    input.value = "";
    if (!file.size || file.size > 10000000) {
      status.textContent = "Gunakan berkas tidak kosong hingga 10 MB.";
      return;
    }
    input.disabled = true;
    try {
      const buf = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
      if (!root.contains(input) || !box.checked || P.rows[i] !== row) return;
      const digest = Array.from(new Uint8Array(buf), (b) =>
        b.toString(16).padStart(2, "0"),
      ).join("");
      if (row[4] && row[4] !== "-") {
        status.textContent =
          "Baris " +
          (i + 1) +
          (String(row[4]).toLowerCase() === digest
            ? " · Sidik cocok."
            : " · Berkas berbeda. Sidik lama dipertahankan.");
        return;
      }
      const cell = Q(`[data-cell="${i},4"]`);
      cell.value = digest;
      cell.dispatchEvent(new Event("input", { bubbles: true }));
      save();
      status.textContent =
        "Sidik tercatat di baris " + (i + 1) + ". Simpan berkas asli di perangkat.";
    } catch {
      status.textContent = "Sidik gagal dihitung. Periksa berkas dan gunakan HTTPS.";
    } finally {
      box.checked = false;
      input.disabled = true;
    }
  }
  function sketch(k, row) {
    const [a, b, x, y] = row;
    let drawing;
    if (k === "drawing") {
      const zoom = Math.min(238 / a, 106 / b),
        w = a * zoom,
        h = b * zoom,
        left = 146 - w / 2,
        right = 146 + w / 2,
        top = 116 - h / 2,
        bottom = 116 + h / 2;
      drawing = `<g stroke="currentColor" fill="none" stroke-width="1.6">
        <rect x="${left}" y="${top}" width="${w}" height="${h}"/>
        <circle cx="370" cy="116" r="${h / 2}"/>
        <path stroke-dasharray="14 3 3 3" stroke-width="1" d="M10 116H438M370 51V181"/>
        <path stroke="#cf753a" d="M${left} ${top}V39m0 7H${right}M${right} 39V${top}M${left - 4} 50l8 -8M${right - 4} 50l8 -8M370 ${top}V${bottom}"/>
      </g><text x="146" y="29">L ${compact(a)} mm</text><text x="370" y="29">Ø ${compact(b)} mm</text>
      <text x="146" y="205">Samping</text><text x="370" y="205">Ujung</text>`;
    } else {
      drawing = `<g fill="none" stroke="currentColor" stroke-width="2">
      <path d="M15 109H151m-10 -6l10 6 -10 6M211 109H244V48H428m-10 -6l10 6 -10 6M244 109V170H428m-10 -6l10 6 -10 6"/>
      <circle cx="181" cy="109" r="28" stroke="#cf753a" stroke-width="3"/>
      <path d="M162 109h15l18 -14M177 109l18 14"/></g>
      <text x="82" y="91">F ${compact(a)}</text><text x="336" y="32">A ${compact(x)}</text>
      <text x="336" y="154">B ${compact(y)}</text><text x="153" y="201">Pembagi · t/h</text>`;
    }
    return `<svg role="img" aria-label="${instruments[k].name}" viewBox="0 0 450 220" fill="currentColor" font-size="17" text-anchor="middle">${drawing}</svg>`;
  }
  function supportResults(p, d) {
    if (["drawing", "symbols"].includes(p.k)) {
      const i = d.rows.length - 1;
      return `<div class="sketch"><h3>${instruments[p.k].name} · baris ${i + 1}</h3>
        ${P.step === 3 && i ? `<label class="field">Tampilkan baris<select id="tf-view-row">${d.rows.map((_, j) => `<option value="${j}" ${i === j ? "selected" : ""}>${j + 1}</option>`).join("")}</select></label>` : ""}
        <div class="tf-sketch">${sketch(p.k, d.rows[i])}</div></div>`;
    }
    if (p.k === "references") {
      return `<div class="stack"><h3>Daftar sumber ringkas</h3>${d.rows
        .filter((r) => r[4] === "Unik")
        .map((r) => `<p class="citation">${esc(r[5])}</p>`)
        .join("")}</div>`;
    }
    if (p.k === "glossary" && P.step === 3) {
      return `<label class="field">Cari istilah Indonesia atau Inggris<input id="tf-term-filter" type="search" maxlength="100"></label>`;
    }
    return "";
  }
  function hasImportHeader(rows) {
    const m = moduleFor(P);
    if (!m.textCols) return rows[0].every((x) => !Number.isFinite(num(x)));
    // Preserve the first entry in a headerless glossary, even when all cells are text.
    return m.cols.every((name) => rows[0].some((x) => termKey(String(x)) === termKey(name)));
  }
  function emptyLabRow(m) {
    const row = Array(m.cols.length).fill("");
    if (P.k === "fieldbook") row[4] = "-";
    for (const j of m.optional || []) row[j] = "-";
    return row;
  }
  function editableCell(m, v, i, j) {
    const text = m.textCols?.includes(j);
    const value =
      j === 2 && isGold(P) && Number.isFinite(num(v))
        ? String(displayGrade(P, num(v))).replace(".", ",")
        : v;
    return `<input inputmode="${text ? "text" : "decimal"}" aria-label="${m.cols[j]} baris ${i + 1}" data-cell="${i},${j}" maxlength="${text ? 240 : 32}" value="${esc(value)}">`;
  }
  function worksheetEditor(m) {
    return `<div class="worksheet stack">
        ${P.rows
          .map(
            (row, i) => `<fieldset>
          <legend>${m.entry} ${i + 1}</legend>
          <div class="sheet-fields">${row
            .map((v, j) => {
              const attrs = `data-cell="${i},${j}" aria-label="${m.cols[j]} baris ${i + 1}"`;
              const choices = m.choices?.[j];
              let control;
              if (choices) {
                const selected = num(v);
                control = `<select ${attrs} aria-describedby="tf-choice-${i}"><option value="">Pilih sila…</option>${choices.map((l, k) => `<option value="${k + 1}" ${selected === k + 1 ? "selected" : ""}>Sila ${k + 1} · ${esc(l)}</option>`).join("")}</select>
                  <small class="choice-detail" id="tf-choice-${i}" aria-live="polite">${esc(choices[selected - 1])}</small>`;
              } else if (m.textCols.includes(j)) {
                const optional = m.optional.includes(j);
                control = `<textarea ${attrs} maxlength="240" rows="2" ${optional ? 'placeholder="Boleh disusulkan"' : ""}>${esc(v === "-" && optional ? "" : v)}</textarea>`;
              } else {
                control = `<input ${attrs} inputmode="decimal" maxlength="32" value="${esc(v)}" placeholder="${esc(m.hints?.[j] || "")}">`;
              }
              return `<label class="field ${choices || (!m.choices && row.length % 2 === 1 && j === row.length - 1) ? "wide" : ""}"><span>${m.cols[j]}${m.optional.includes(j) ? " <small>· opsional</small>" : ""}</span>${control}</label>`;
            })
            .join("")}</div>
          ${P.rows.length > 1 ? btn("remove:" + i, "Hapus " + m.entry.toLowerCase() + " " + (i + 1), "bin", "link muted") : ""}
        </fieldset>`,
          )
          .join("")}
      </div>`;
  }
  function worksheetReview(p, d, interactive) {
    const m = moduleFor(p);
    const count = d.pending.filter(Boolean).length;
    const indices = d.order || d.rows.map((_, i) => i);
    return `<section class="review-board stack"><div class="between">
        <h3>${m.board}</h3>
        ${interactive ? btn("outline", "Unduh teks", "download", "tool") : ""}</div>
        ${interactive && count ? `<label class="check"><input type="checkbox" id="tf-pending">Hanya yang perlu ditinjau (${count})</label>` : ""}
        <div class="review-list">
        ${indices
          .map((i) => {
            const row = d.rows[i],
              pending = d.pending[i];
            const status = p.k === "values" ? row.at(-2) : row.at(-1);
            const title =
              p.k === "values" ? `Sila ${row[0]} · ${row.at(-1)}` : row[m.textCols[0]];
            return `<article class="record" data-pending="${pending}">
            <div class="between"><small class="mono">${m.entry} ${i + 1}</small><span class="tag ${pending ? "warning" : "success"}">${esc(status)}</span></div>
            <h4>${esc(title).replaceAll("/", "/<wbr>")}</h4>
            <dl>${row
              .map((v, j) => {
                if (
                  p.k === "values"
                    ? j === 0 || j >= m.cols.length
                    : j === m.textCols[0] || j === row.length - 1
                )
                  return "";
                const entry = typeof v === "number" ? fmt(v, 5) : v;
                return `<div><dt>${esc(d.head[j])}</dt><dd>${entry === "-" ? "Belum dicatat" : esc(entry)}</dd></div>`;
              })
              .join("")}</dl>
            ${interactive ? btn("revise:" + i, "Sunting " + m.entry.toLowerCase() + " " + (i + 1), "edit", "link") : ""}
          </article>`;
          })
          .join("")}</div></section>`;
  }
  function worksheetText(p) {
    const m = moduleFor(p),
      d = calc(p);
    const lines = [
      p.name,
      p.course + (p.curriculum ? " · " + p.curriculum.campus + " " + p.curriculum.code : ""),
      p.date + " · " + p.code,
      p.source,
      p.origin || "",
      m.board.toUpperCase(),
    ];
    for (const i of d.order || d.rows.map((_, i) => i)) {
      lines.push("", m.entry + " " + (i + 1));
      d.rows[i].forEach((v, j) =>
        lines.push(
          d.head[j],
          "  " + (v === "-" ? "Belum dicatat" : typeof v === "number" ? compact(v) : v),
        ),
      );
    }
    lines.push("", d.method, d.interpretation, p.note || "");
    download(
      new Blob([lines.join(nl)], { type: "text/plain;charset=utf-8" }),
      p.k + "-catatan.txt",
    );
  }
  function dataPage() {
    const m = moduleFor(P),
      s = P.k === "sieve",
      g = P.k === "grade";
    return `<div class="split">${panel(`<div class="between"><h2>${m.textCols ? "Isi dokumen" : "Data pengujian"}</h2><div class="cluster">${btn("upload", "Unggah data", "upload", "tool")}${btn("paste", "Tempel", "copy", "tool")}${btn("template:" + instrument(P), "Templat", "download", "tool")}</div></div>
 ${m.textCols ? `<p class="small">${m.tip}</p>` : ""}
 ${m.entry ? worksheetEditor(m) : `<div class="table-box"><table class="data"><thead><tr><th>No.</th>${m.cols.map((l) => "<th>" + l + "</th>").join("")}${!g ? "<th></th>" : ""}</tr></thead><tbody>${P.rows.map((row, i) => `<tr><td class="muted">${i + 1}</td>${row.map((v, j) => `<td>${j === 0 && (g || (s && i === P.rows.length - 1)) ? esc(v) : editableCell(m, v, i, j)}</td>`).join("")}${g ? "" : `<td>${(s && i === P.rows.length - 1) || P.rows.length <= (m.min || 2) ? "" : sq("remove:" + i, "Hapus baris " + (i + 1), "bin", "plain muted")}</td>`}</tr>`).join("")}</tbody></table></div>`}
 <div class="between">${!g && m.max !== 1 ? btn("add", m.entry ? "Tambah " + m.entry.toLowerCase() : "Tambah baris", "plus", "link") : ""}${btn("clear", "Kosongkan tabel", "", "link muted")}</div>`)}
 <div class="stack">${panel(`<div class="between"><h3>Ringkasan data</h3><span class="tag" id="tf-source">${esc(P.source)}</span></div><div id="tf-data-info" class="stack" aria-live="polite">${dataInfo()}</div>`)}
 ${P.k === "fieldbook" ? evidencePicker() : ""}${P.k === "tensile" ? elasticFields() : ""}${panel(`<h3 class="row">${ic("book")} Petunjuk</h3><p>${m.entry ? "Kosongkan isian opsional jika belum tersedia. Tanda minus mewakili isian itu dalam CSV. Maksimal 240 karakter per kolom teks." : m.textCols ? "Gunakan satu baris per entri, maksimal 240 karakter per sel teks. Tanda minus menandai informasi yang belum ada." : m.tip}</p>${P.source.startsWith("Data contoh") && s ? `<div class="callout">Coba ubah massa 50 g menjadi 40 g di baris kedua, lalu periksa neraca massa.</div>` : ""}${btn("restore", "Muat ulang data contoh", "", "btn")}`)}</div></div>`;
  }
  function elasticFields() {
    return panel(
      `<h3>Rentang elastis</h3><p class="small">Pilih sedikitnya tiga baris berurutan dari bagian linear awal kurva. Periksa rentang sebelum menafsirkan modulus dan tegangan luluh.</p><div class="grid">${field("Baris awal", "elasticStart", P.elasticStart ?? "1", "number")}${field("Baris akhir", "elasticEnd", P.elasticEnd ?? "3", "number")}</div>`,
    );
  }
  function pair(a, b) {
    return `<div class="between"><span class="muted">${a}</span><b>${b}</b></div>`;
  }
  function dataInfo() {
    const c = check(P);
    return (
      (P.k === "sieve"
        ? pair("Massa awal", fmt(num(P.params[0])) + " g") +
          pair("Terkumpul", fmt(c.total, 4) + " g") +
          pair("Selisih", (c.diff > 0 ? "+" : "") + fmt(c.diff, 4) + " g")
        : pair("Jumlah baris", P.rows.length)) +
      (c.result?.pending ? pair("Perlu ditinjau", c.result.pending.filter(Boolean).length) : "") +
      `<div class="callout ${!c.ok || c.warn ? "warn" : "ok"}">${!c.ok ? c.list.find((x) => !x.ok).txt : c.warn ? "Ada selisih massa. Periksa di tahap validasi." : "Data siap divalidasi."}</div>`
    );
  }
  function validation() {
    const c = check(P);
    const scope = moduleFor(P).textCols
      ? "Periksa isi, sumber dan izin penggunaan sebelum menyerahkan laporan."
      : "Pemeriksaan ini mencakup konsistensi angka. Tetap cek kalibrasi alat dan prosedur percobaan.";
    return `<div class="split">${panel(intro("Pemeriksaan data", esc(P.name) + " · " + esc(P.code)) + line + c.list.map((v) => `<div class="tick ${v.ok ? (v.warn ? "maybe" : "") : "no"}">${ic(v.ok && !v.warn ? "check" : "warn", 20)}<div><b>${v.title}</b><p>${v.txt}</p></div></div>`).join("") + line + btn("step:1", "Perbaiki data", "edit", "btn"))}
 ${panel(`<h3>Hasil validasi</h3><div class="callout ${c.ok && !c.warn && !c.result?.notice ? "ok" : "warn"}"><b>${!c.ok ? "Perlu perbaikan" : c.warn ? "Perlu konfirmasi" : c.result?.notice ? "Perhatikan batas interpretasi" : "Semua pemeriksaan lolos"}</b><br>${!c.ok ? "Kembali ke tabel data untuk memperbaiki kesalahan." : c.warn ? "Perbaiki data atau masukkan catatan sebelum melanjutkan. Selisih tidak dikoreksi otomatis." : "Kamu bisa menjalankan analisis sekarang."}</div>${P.k === "sieve" ? '<p class="small">Persen lolos dihitung dari massa terkumpul, termasuk pan. Batas toleransi mengikuti modul laboratorium kamu.</p>' : ""}${c.result?.notice ? `<p>${esc(c.result.notice)}</p>` : ""}${c.warn && c.ok ? note("Catatan selisih (wajib)", "why", "Contoh: Sudah ditimbang ulang, selisih masih ada.") : `<p class="small">${scope}</p>`}<div class="bad small" id="tf-err" role="alert"></div>`)}</div>`;
  }
  const unavailable = "Tidak tersedia";
  function metric(k, v, i) {
    if (v == null) return `<span class="number"><small>${unavailable}</small></span>`;
    return `<span class="number">${val(k, v, i)} <small>${esc(moduleFor(P).metrics[i][1] || P.unit || "")}</small></span>`;
  }
  function table(head, rows) {
    return `<div class="table-box"><table><thead><tr>${head.map((x) => "<th>" + x + "</th>").join("")}</tr></thead><tbody>${rows.map((row) => "<tr>" + row.map((x) => "<td>" + (typeof x === "number" ? fmt(x, 6) : esc(x ?? unavailable)) + "</td>").join("") + "</tr>").join("")}</tbody></table></div>`;
  }
  function refs() {
    return db.projects.filter((p) => {
      if (!compatible(P, p) || p.id === P.id || !p.rows.length || comparisonIssue(P, p))
        return false;
      const status = check(p);
      return status.ok && (!status.warn || p.why.trim());
    });
  }
  function refP() {
    if (P.snapshot) return P.snapshot;
    const example = { ...make(instrument(P), true), id: "example", demo: true, date: P.date };
    if (P.k === "convert") {
      example.context.pair = P.context.pair;
      example.name = "Konversi " + P.context.pair + " · B";
    }
    if (P.k === "grade" && !P.assay) {
      delete example.assay;
      example.name = "Contoh neraca · B";
    }
    return example;
  }
  function graph(p, other = null, print = false) {
    const m = moduleFor(p),
      d = calc(p),
      e = other ? calc(other) : null,
      s = p.k === "sieve",
      g = p.k === "grade",
      log = s && p.log;
    const W = print ? 640 : root.clientWidth < 580 ? 340 : 600,
      H = W === 340 ? 255 : 296,
      L = 53,
      R = W - 25,
      T = 29,
      B = H - 50;
    const orange = "#eb5a14",
      blue = db.dark && !print ? "#75b6ff" : "#3176b9",
      fg = db.dark && !print ? "#cdd5de" : "#515e6f",
      grid = db.dark && !print ? "#393e47" : "#e1e6eb";
    const overlays = e ? [] : d.lines || [];
    const all = d.pts.concat(e?.pts || [], ...overlays.map((l) => l.pts)),
      xs = all.map((x) => x[0]),
      ys = all.map((x) => x[1]),
      scatter =
        m.scatter || ["arrhenius", "stats", "calibration", "kinetics", "vickers"].includes(p.k);
    let min = g ? -0.5 : log || experiments[p.k] ? Math.min(...xs) : 0,
      max = g ? 2.5 : Math.max(...xs);
    if (min === max) {
      if (log) {
        min /= 2;
        max *= 2;
      } else {
        min -= 1;
        max += 1;
      }
    }
    const floor = Math.min(...ys),
      ceil = Math.max(...ys);
    const auto = m.autoRange || ["arrhenius", "stats", "vickers"].includes(p.k);
    const extra = (ceil - floor || Math.abs(ceil) || 1) * 0.09;
    let ymin = auto || floor < 0 ? floor - extra : 0;
    let ymax = s || p.k === "phase" ? 100 : ceil + extra;
    // Counts and publication years are integers, even with one entry.
    let intervals = 5;
    if (m.textCols && !m.fractional) {
      ymin = p.k === "references" ? floor - 1 : 0;
      const range = ceil - ymin + 1;
      intervals = Math.min(5, range);
      ymax = ymin + intervals * Math.ceil(range / intervals);
    }
    const X = (x) =>
        L + (R - L) * (log ? Math.log(x / min) / Math.log(max / min) : (x - min) / (max - min)),
      Y = (y) => B - ((y - ymin) / (ymax - ymin)) * (B - T);
    const txt = (x, y, t, anchor = "middle", color = fg) =>
      `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="system-ui,sans-serif" font-size="12" fill="${color}">${t}</text>`;
    const path = (p, c, w = 1, dash = "") =>
      `<path d="${p}" stroke="${c}" stroke-width="${w}" fill="none" stroke-dasharray="${dash}" stroke-linecap="round" stroke-linejoin="round"/>`;
    let svg = `<svg class="chart" role="img" aria-label="${m.axis[1]} menurut ${m.axis[0]}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}">${txt(3, 13, m.axis[1] + (p.k === "stats" ? " (" + esc(p.unit) + ")" : ""), "start")}${txt((L + R) / 2, H - 5, m.axis[0] + (log ? " · log" : ""))}`;
    const label = (n) =>
      Math.abs(n) >= 1e5
        ? new Intl.NumberFormat("id-ID", {
            notation: "compact",
            maximumFractionDigits: 1,
          }).format(n)
        : n !== 0 && Math.abs(n) < 0.001
          ? n.toExponential(1)
          : fmt(n, Math.abs(n) > 100 ? 0 : Math.abs(n) >= 1 ? 2 : 4);
    for (let j = 0; j <= intervals; j++) {
      const y = ymin + ((ymax - ymin) * j) / intervals;
      svg += path(`M${L} ${Y(y)}H${R}`, grid) + txt(L - 7, Y(y) + 4, p.k === "references" ? String(y) : label(y), "end");
    }
    let ticks = g
      ? [0, 1, 2]
      : log || m.discrete || p.k === "finance" || m.axis[0] === "Nomor unit"
        ? [...new Set(xs)].sort((a, b) => a - b)
        : Array.from({ length: 6 }, (_, i) => min + ((max - min) * i) / 5);
    let last = -100;
    ticks.forEach((x, i) => {
      if (X(x) - last < 46 || (!g && i < ticks.length - 1 && R - X(x) < 42)) return;
      last = X(x);
      svg += txt(
        X(x),
        B + 20,
        p.k === "finance" ? String(x) : g ? ["Umpan", "Konsentrat", "Tailing"][i] : label(x),
      );
    });
    function draw(ar, c, second) {
      if (g) {
        const w = (R - L) / (e ? 10 : 6);
        ar.forEach(
          ([x, y]) =>
            (svg += `<rect x="${X(x) + (e ? (second ? 2 : -w - 2) : -w / 2)}" y="${Y(y)}" width="${w}" height="${Math.max(0, B - Y(y))}" rx="3" fill="${c}"><title>${fmt(y, 6)} ${isGold(p) ? "g" : "kg"}</title></rect>`),
        );
        return;
      }
      if (s && !log) {
        let a = [];
        ar.forEach(([x, y], i) => {
          if (i) {
            let [x0, y0] = ar[i - 1];
            for (let k = 1; k < 12; k++)
              a.push([x0 * (x / x0) ** (k / 12), y0 + ((y - y0) * k) / 12]);
          }
          a.push([x, y]);
        });
        ar = a;
      }
      let curve = ar.map(([x, y], i) => (i ? "L" : "M") + X(x) + " " + Y(y)).join(" ");
      if (!second && !e && !scatter && !experiments[p.k])
        svg += `<defs><linearGradient id="lab-grad" x1="0" x2="0" y1="0" y2="1"><stop stop-color="${c}" stop-opacity=".18"/><stop offset="1" stop-color="${c}" stop-opacity=".015"/></linearGradient></defs><path d="${curve}L${X(ar.at(-1)[0])} ${B}H${X(ar[0][0])}Z" fill="url(#lab-grad)"/>`;
      if (!scatter) svg += path(curve, c, 2.5, second ? "6 4" : "");
      if (scatter || ar.length < 600)
        (second ? e : d).pts.forEach(
          ([x, y]) =>
            (svg += `<circle cx="${X(x)}" cy="${Y(y)}" r="3.7" fill="${c}" stroke="white" stroke-width="1.1"><title>${fmt(x, 4)} · ${fmt(y, 4)}</title></circle>`),
        );
    }
    overlays.forEach((line, i) => {
      if (m.series && m.scatter) {
        for (const [x, y] of line.pts)
          svg += `<rect x="${X(x)-3.5}" y="${Y(y)-3.5}" width="7" height="7" fill="${blue}"><title>${esc(line.label)} · ${fmt(y, 5)}</title></rect>`;
        return;
      }
      svg += path(
        line.pts.map(([x, y], j) => (j ? "L" : "M") + X(x) + " " + Y(y)).join(" "),
        i ? "#189683" : blue,
        2.3,
        i ? "2 4" : "7 4",
      );
    });
    if (e) draw(e.pts, blue, true);
    draw(d.pts, orange, false);
    if (!e) {
      let lastLabel = -Infinity;
      for (const [x, y, label] of d.markers || []) {
        svg += `<circle cx="${X(x)}" cy="${Y(y)}" r="5.4" fill="${blue}" stroke="white" stroke-width="1.5"><title>${esc(label)}</title></circle>`;
        if (X(x) - lastLabel > 68 || p.k === "phase") {
          const reverse = X(x) > R - 64 || label === "α";
          svg += txt(
            X(x) + (reverse ? -8 : 8),
            Y(y) - 9,
            esc(label),
            reverse ? "end" : "start",
          );
          lastLabel = X(x);
        }
      }
    }
    if (s && !e && d.vals[p.metric] !== null) {
      const x = X(d.vals[p.metric]),
        y = Y([10, 50, 80][p.metric]);
      svg +=
        path(`M${L} ${y}H${x}V${B}`, fg, 1.2, "4 4") +
        `<circle cx="${x}" cy="${y}" r="5.6" fill="${orange}" stroke="white" stroke-width="2"/>` +
        txt(
          x < L + 38 ? x + 12 : x - 10,
          y - 13,
          m.metrics[p.metric][0],
          x < L + 38 ? "start" : "end",
          fg,
        );
    }
    if (s && e) {
      svg += path(`M${L} ${Y(80)}H${R}`, fg, 1, "3 5");
      for (const [size, color] of [
        [d.vals[2], orange],
        [e.vals[2], blue],
      ]) {
        if (size !== null)
          svg +=
            path(`M${X(size)} ${Y(80)}V${B}`, color, 1.2, "4 4") +
            `<circle cx="${X(size)}" cy="${Y(80)}" r="5" fill="${color}" stroke="white"><title>D80 · ${fmt(size, 6)} µm</title></circle>`;
      }
    }
    return svg + "</svg>";
  }

  function warning(p) {
    let c = check(p);
    if (c.result?.notice) return `<div class="callout warn">${esc(c.result.notice)}</div>`;
    return c.warn
      ? `<div class="callout warn"><b>Selisih massa ${esc(p.code)} · ${fmt(c.diff, 5)} g</b><br>${esc(p.why)}</div>`
      : "";
  }
  function seriesSuffix(p) {
    const name = moduleFor(p).series;
    return name ? " · " + name : "";
  }
  function legend(p, q = null) {
    return `<div class="row"><span class="legend"><i></i>${esc(p.code)} · ${esc(p.name)}${seriesSuffix(p)}${{ thermo: " · CO", coal: " · diterima", safety: " · awal", thermal: " · terukur", finance: " · dasar", composite: " · Voigt" }[p.k] || ""}${p.k === "phase" ? " · α" : ""}${p.k === "stats" ? " · " + esc(p.unit) : ""}</span>${!q ? (calc(p).lines || []).map((l, i) => `<span class="legend ref"><i style="background:${i ? "#189683" : "var(--alt)"}"></i>${esc(l.label)}</span>`).join("") : ""}${q ? `<span class="legend ref"><i></i>${esc(q.code)} · ${esc(q.name)}${seriesSuffix(q)}${p.k === "phase" ? " · α" : ""}</span>` : ""}</div>`;
  }
  function figure(p, q = null) {
    return panel(`<div class="between"><h3>${q ? "Perbandingan sampel" : { sieve: "Distribusi ukuran partikel", grade: "Distribusi logam", corrosion: "Laju korosi rata-rata", tensile: "Kurva tegangan–regangan" }[p.k] || moduleFor(p).title}</h3><div class="cluster">${p.k === "sieve" ? `<div class="seg">${btn("log", "Log", "", p.log ? "on" : "")}${btn("linear", "Linear", "", !p.log ? "on" : "")}</div>` : ""}${btn("png", "PNG", "download", "tool")}</div></div><figure id="tf-graph">${graph(p, q)}</figure>${legend(p, q)}
`);
  }
  function detailsFor(p, d) {
    const details = (moduleFor(p).fields || []).map(([key, label]) => [
      label,
      p.context?.[key] || "",
    ]);
    if (specialtyCatalog[p.k])
      details.push(["Acuan metode", "ThermoForge Lab R4 · " + p.k + " · v1"]);
    if (evidenceCatalog[p.k])
      details.push(["Acuan metode", "ThermoForge Lab R5 · " + p.k + " · v1"]);
    if (supportCatalog[p.k] || commonCatalog[p.k])
      details.push(["Acuan metode", "ThermoForge Lab " + moduleFor(p).release + " · " + p.k + " · v1"]);
    if (p.evidence) details.push(["Berkas foto asli", p.evidence.name]);
    if (p.k === "stats")
      details.push(["Satuan", p.unit], ["Kelompok pada ringkasan", d.additional.rows[0][0]]);
    if (p.conditions) details.push(["Kondisi dasar", p.conditions]);
    if (p.rateModel) details.push(["Model laju", p.rateModel]);
    if (p.k === "corrosion")
      details.push([
        "Batas metode",
        "Kehilangan massa rata-rata tidak menentukan kedalaman sumuran.",
      ]);
    if (d.elastic) {
      const { modulus, r2, yieldStress, yieldStrain, reason } = d.elastic;
      details.push(
        ["Rentang elastis", `Baris ${p.elasticStart ?? 1} hingga ${p.elasticEnd ?? 3}`],
        ["Modulus Young (GPa)", modulus ?? unavailable],
        ["R² elastis", r2 ?? unavailable],
        ["Rp0,2 (MPa)", yieldStress ?? unavailable],
        ["Regangan saat Rp0,2 (%)", yieldStrain ?? unavailable],
        [
          "Metode elastis",
          "E dari kemiringan regresi tegangan terhadap regangan fraksional (R² ≥ 0,99). Rp0,2 dari perpotongan terinterpolasi dengan garis sejajar yang digeser 0,2% regangan.",
        ],
      );
      if (reason) details.push(["Catatan", reason]);
    }
    return details;
  }
  function surveyMap(p, d) {
    if (p.k !== "marine") return "";
    const height = num(p.params[0]), width = num(p.params[1]);
    const points = new Map(d.rows.map(row => [row[4], row]));
    const peak = d.vals[1];
    const cells = Array.from({length: height * width}, (_, i) => {
      const row = points.get(i + 1);
      if (!row) return '<span class="void" role="img" aria-label="Belum diukur" title="Belum diukur"></span>';
      const [y, x, start, end, point, loss, , status] = row;
      const note = `Titik ${point} · baris ${y}, kolom ${x} · ${fmt(start, 5)} → ${fmt(end, 5)} mm · Δ ${fmt(loss, 5)} mm · ${status}`;
      const color = status === "Dalam batas galat" ? "faint" : loss < 0 ? "gain" :
        loss >= 0.75 * peak ? "strong" : loss >= 0.4 * peak ? "middle" : "mild";
      return `<button type="button" class="${color}" aria-label="${note}" data-reading="${note}" title="${note}" aria-pressed="false">${fmt(end, 4)}</button>`;
    });
    return `<section class="survey"><h3>Peta tebal akhir · mm</h3>
      <div class="survey-wrap"><div class="survey-cells" style="--width:${width}" role="group" aria-label="Ketebalan akhir, ${height} baris dan ${width} kolom">${cells.join("")}</div></div>
      <div class="survey-key small"><span class="mild">Susut kecil</span><span class="strong">Susut besar</span><span class="faint">Dalam galat</span><span class="gain">Bertambah</span><span class="void">Belum diukur</span></div>
      <p class="small">Baca dari kiri atas. Warna menunjukkan susut relatif terhadap maksimum pada peta ini. Angka menunjukkan tebal akhir.</p>
      <output aria-live="polite">Pilih titik untuk melihat pasangan bacaan dan selisihnya.</output></section>`;
  }
  function highlightReading(el) {
    const group = el.closest(".survey");
    group.querySelector('[aria-pressed="true"]')?.setAttribute("aria-pressed", "false");
    el.setAttribute("aria-pressed", "true");
    group.querySelector("output").textContent = el.dataset.reading;
  }
  function streamList(p, d) {
    if (p.k !== "plant") return "";
    const maximum = Math.max(...d.rows.map((row) => row[2]));
    const label = (id, from) =>
      id === 0 ? (from ? "Umpan" : "Produk") : id === 99 ? "Residu" : "Unit " + id;
    return `<section class="streams"><h3>Aliran kering · ${esc(p.context.metal)}</h3><p class="small">Panjang batang menunjukkan massa aliran. Angka di bawahnya menunjukkan massa unsur.</p>
      ${d.rows.map(([from, to, mass, grade, , , metal]) => `<div class="stream"><span>${label(from, true)}</span><div><b>${fmt(mass, 5)} t</b><div class="stream-bar"><i style="width:${(mass / maximum) * 100}%"></i></div><small>${fmt(metal, 5)} t · ${fmt(grade, 4)}%</small></div>${ic("right", 16)}<span>${label(to, false)}</span></div>`).join("")}</section>`;
  }
  function extraResults(p, d) {
    const rows = detailsFor(p, d);
    const summary = d.additional;
    return (
      (rows.length
        ? `<div class="stack">${rows.map(([k, v]) => pair(k, typeof v === "number" ? fmt(v, 5) : esc(v))).join("")}</div>`
        : "") +
      (commonCatalog[p.k] && P.step === 3 ? worksheetReview(p, d, true) : "") +
      supportResults(p, d) +
      surveyMap(p, d) +
      streamList(p, d) +
      showPhoto(p) +
      methodSources(p) +
      (summary
        ? `<h3>${summary.title}${p.unit ? " · " + esc(p.unit) : ""}</h3>${table(summary.head, summary.rows)}`
        : "")
    );
  }
  function refreshElastic() {
    const d = calc(P);
    Q("#tf-elastic").innerHTML = extraResults(P, d);
    Q("#tf-plot").innerHTML = figure(P);
  }
  function results() {
    const m = moduleFor(P),
      d = calc(P),
      v = P.metric,
      more = extraResults(P, d);
    return `<div class="stack">${warning(P)}${staleBond() ? '<p class="callout warn">Sumber berubah. Periksa kembali estimasi Bond di Bandingkan.</p>' : ""}<div class="triple">${m.metrics.map(([l, u], i) => `<button class="metric ${i === v ? "sel" : ""}" data-act="metric:${i}" aria-pressed="${v === i}"><span class="between" style="width:100%"><span class="mono">${l}</span>${ic("corner", 14)}</span>${metric(P.k, d.vals[i], i)}<small>${i === v ? "Rincian ditampilkan" : "Lihat perhitungan"}</small></button>`).join("")}</div>
 <div class="split"><div id="tf-plot">${figure(P)}</div>${panel(`<h3 class="row">${ic("book")} ${m.textCols ? "Pemeriksaan" : "Perhitungan"} ${m.metrics[v][0]}</h3><p class="small">${d.method}</p><div class="equation">${d.traces[v]}<br><b class="highlight">${m.metrics[v][0]} = ${d.vals[v] == null ? unavailable : val(P.k, d.vals[v], v) + " " + esc(m.metrics[v][1] || P.unit || "")}</b></div><p>${d.insight(v)}</p>`)}</div>
 ${P.k === "tensile" ? `<div class="split">${elasticFields()}${panel(`<div id="tf-elastic">${more}</div>`)}</div>` : more ? panel(more) : ""}
 <details class="panel" id="tf-result-rows" ${supportCatalog[P.k] || ["arrhenius", "kinetics", "calibration", "heat"].includes(P.k) ? "open" : ""}><summary><b>Tabel hasil · ${d.rows.length} baris</b></summary><div style="margin-top:14px">${table(d.head, d.rows)}</div></details></div>`;
  }
  function gradeDelta(p, q) {
    const { rows, differentFeed } = gradeComparison(p, q);
    return `${differentFeed ? '<p class="callout warn">Massa atau kadar umpan berbeda. Periksa basis sebelum menarik kesimpulan.</p>' : ""}
      <div class="delta">${table(
        ["Parameter", "Awal", "Pembanding", "Selisih"],
        rows.map(([label, v, w, delta, unit]) => [
          label,
          fmt(v, 6),
          fmt(w, 6),
          (delta > 0 ? "+" : "") + fmt(delta, 6) + " " + unit,
        ]),
      )}</div>
      <p>${rows[0][3] > 0 && rows[1][3] < 0 ? "Kadar konsentrat naik, tetapi perolehan logam turun. Bandingkan juga massa konsentrat." : "Selisih dihitung dari pembanding dikurangi nilai awal."}</p>`;
  }
  function processComparison(p, d, e) {
    const items = moduleFor(p).metrics.map(([label, unit], i) => [
      label,
      unit,
      d.vals[i],
      e.vals[i],
    ]);
    if (p.k === "footprint") {
      for (const [idx, label, unit] of [
        [3, "Limbah", "kg/t"],
        [4, "Biaya", "USD/t"],
      ])
        items.push([label, unit, d.additional.rows[idx][2], e.additional.rows[idx][2]]);
    }
    if (p.k === "recycle")
      items.push(["Biaya", "USD/t", d.additional.rows[0][3], e.additional.rows[0][3]]);
    return (
      table(
        ["Parameter", "Awal", "Pembanding", "Selisih"],
        items.map(([l, u, v, w]) => {
          const unit = u === "%" ? "poin %" : u;
          return [
            l + (u ? " (" + u + ")" : ""),
            v ?? unavailable,
            w ?? unavailable,
            v == null || w == null ? "Tidak dihitung" : fmt(w - v, 5) + " " + unit,
          ];
        }),
      ) +
      '<p class="small">Selisih adalah nilai pembanding dikurangi nilai awal.</p>'
    );
  }
  function comparisonTable(p, q) {
    if (p.k === "grade") return gradeDelta(p, q);
    const d = calc(p),
      e = calc(q);
    if (processCatalog[p.k]) return processComparison(p, d, e);
    return (
      table(
        ["Parameter", "Awal", "Pembanding", "Perubahan"],
        moduleFor(p).metrics.map(([l, u], i) => {
          const v = d.vals[i],
            w = e.vals[i],
            diff = v && w !== null && !(p.k === "heat" && i === 0) ? (100 * (w - v)) / v : null;
          return [
            l + (u || p.unit ? " (" + esc(u || p.unit) + ")" : ""),
            val(p.k, v, i),
            val(p.k, w, i),
            diff === null ? "Tidak dihitung" : (diff > 0 ? "+" : "") + fmt(diff) + "%",
          ];
        }),
      ) +
      '<p class="small">Persentase menunjukkan perubahan terhadap nilai awal.</p>'
    );
  }
  function bondValues() {
    const b = P.bond,
      q = refP();
    if (b.mode === "paired" && !P.snapshot && !P.source.startsWith("Data contoh"))
      throw new RangeError(
        "Pilih proyek produk di daftar pembanding atau masukkan P80 manual.",
      );
    return bondResult(b, calc(P).vals[2], b.mode === "paired" ? calc(q).vals[2] : null);
  }
  const staleBond = () => P.bond && sourceChanged(P.bond, P, refP(), db.projects);
  function bondSummary() {
    const b = P.bond;
    if (!b) return "";
    if (!b.saved)
      return '<p class="callout warn">Estimasi Bond belum dihitung. Lengkapi data di tahap Bandingkan.</p>';
    const changed = staleBond();
    // Show the archived estimate only with its original feed and product.
    const q = refP(),
      old = b.saved;
    if (
      old.feed !== sieveRevision(P) ||
      (b.mode === "paired" && old.product !== sieveRevision(q))
    )
      return '<p class="callout warn">Sumber berubah. Periksa kembali data dan hitung ulang energi Bond.</p>';
    let v;
    try {
      v = bondValues();
    } catch {
      return '<p class="callout warn">Hitung ulang energi Bond dengan data yang valid.</p>';
    }
    return `<div class="stack bond-summary">
      ${changed ? '<div class="callout warn">Sumber berubah. Ini hasil arsip. Pilih ulang produk untuk memperbarui kurva.</div>' : ""}
      <div class="between"><h3>Energi penggerusan · Bond</h3><small>${revisionLabel(old.at)}</small></div>
      <div><div class="bond-total">${fmt(v.energy, 5)} kWh/t</div>
      ${v.total !== null ? `<b>${fmt(v.total, 5)} kWh untuk ${fmt(num(b.mass), 5)} t</b>` : ""}</div>
      <p>F80 · ${esc(P.name)} · ${fmt(v.f, 6)} µm<br>P80 · ${esc(b.mode === "manual" ? b.pSource : q.name)} · ${fmt(v.p, 6)} µm<br>Wi · ${fmt(v.wi, 6)} kWh/t · ${esc(b.source)}</p>
      <div class="equation">W = 10 × Wi × (1/√P80 − 1/√F80)<br>10 × ${fmt(v.wi, 6)} × (1/√${fmt(v.p, 6)} − 1/√${fmt(v.f, 6)})</div>
      <p class="small">Ukuran dalam µm, basis ton metrik. Estimasi Bond untuk penggerusan. Konsumsi listrik aktual perlu diukur.</p>
    </div>`;
  }
  function bondPanel(q) {
    const b = P.bond;
    if (!b)
      return panel(
        `<h3>Energi penggerusan</h3><p>Gunakan D80 sampel ini sebagai F80. Pilih produk dari operasi yang sama atau masukkan P80 manual.</p>${btn("bondStart", "Estimasi energi Bond", "scale", "btn")}`,
      );
    const manual = b.mode === "manual";
    const field = (key, title, placeholder, numeric = false) =>
      `<label class="field">${title}<input data-bond="${key}" value="${esc(b[key])}" maxlength="${numeric ? 32 : 160}" ${numeric ? 'inputmode="decimal"' : ""} placeholder="${placeholder}"></label>`;
    return panel(`<div class="between"><h3>Estimasi energi Bond</h3>${btn("bondOff", "Lepas analisis", "", "link")}</div>
      <p>F80 umpan · ${fmt(calc(P).vals[2], 6)} µm</p>
      <div class="seg">${btn("bondMode:paired", "D80 pembanding", "", manual ? "" : "on")}${btn("bondMode:manual", "P80 manual", "", manual ? "on" : "")}</div>
      ${manual ? "" : `<p>P80 produk · ${fmt(calc(q).vals[2], 6)} µm · ${esc(q.name)} (${esc(q.source)})</p>`}
      <div class="bond-grid">
       ${manual ? field("manual", "P80 (µm)", "100", true) + field("pSource", "Sumber P80", "Uji produk B") : ""}
       ${field("wi", "Wi (kWh/t)", "12", true)}${field("mass", "Tonase (t) · opsional", "10", true)}
       <div class="wide">${field("source", "Sumber Wi", "Laporan uji indeks kerja")}</div>
      </div>
      <label class="check"><input type="checkbox" data-bond="same" ${b.same ? "checked" : ""}>Umpan dan produk berasal dari operasi yang sama.</label>
      <div id="bond-error" role="alert" class="bad"></div>
      ${btn("bondCalc", b.saved ? "Hitung ulang" : "Hitung energi", "", "btn accent")}
      <div class="bond-result" aria-live="polite">${b.saved ? bondSummary() : ""}</div>`);
  }
  function compare() {
    const m = moduleFor(P),
      q = refP(),
      issue = comparisonIssue(P, q),
      manual = P.bond?.mode === "manual";
    return `<div class="split"><div class="stack">
      ${figure(P, manual || issue ? null : q)}
      ${issue ? `<p class="callout warn">${esc(issue)}</p>` : manual ? "" : panel(`<h3>Perubahan dari ${esc(P.code)} ke ${esc(q.code)}</h3>${comparisonTable(P, q)}`)}
      ${panel(`<h3>Bahan pembahasan</h3><p>${m.ask}</p>${note("Catatan interpretasi", "note", "Tuliskan temuan dan faktor yang perlu diperiksa…")}${manual || issue ? "" : `<label class="check"><input type="checkbox" data-k="comparison" ${P.comparison ? "checked" : ""} ${P.bond ? "disabled" : ""}>Sertakan perbandingan di laporan</label>`}`)}
      </div><div class="stack">
      ${
        manual
          ? warning(P)
          : panel(
              `<h3>Pilih pembanding</h3><label class="field">Proyek dengan modul sama<select id="tf-ref"><option value="example">Contoh · ${esc(m.other)}</option>${P.snapshot ? '<option value="snapshot" selected>Salinan · ' + esc(q.name) + "</option>" : ""}${refs()
                .map((p) => `<option value="${p.id}">${esc(p.name)} · ${esc(p.code)}</option>`)
                .join(
                  "",
                )}</select></label><p class="small">${esc(q.source)} · ${esc(q.date)} · ${q.rows.length} baris</p>${m.fields?.length ? `<p class="small">${m.fields.map(([key]) => esc(q.context[key])).join(" · ")}</p>` : ""}${warning(P)}${warning(q)}`,
            )
      }
      ${P.k === "sieve" ? bondPanel(q) : ""}</div></div>`;
  }
  function bondCalculate() {
    const b = P.bond;
    try {
      if (b.mode === "paired" && P.snapshot && !P.snapshot.demo) {
        const current = refs().find((t) => t.id === P.snapshot.id);
        if (!current || sieveRevision(P.snapshot) !== sieveRevision(current))
          throw new RangeError(
            "Sumber berubah. Pilih ulang produk yang valid dari daftar pembanding.",
          );
      }
      const values = bondValues();
      const q = refP();
      b.saved = {
        ...values,
        feed: sieveRevision(P),
        product: b.mode === "manual" ? "" : sieveRevision(q),
        at: new Date().toISOString(),
      };
      if (b.mode === "paired") P.comparison = true;
      save();
      render();
      Q(".bond-result").scrollIntoView({ block: "nearest" });
    } catch (error) {
      Q("#bond-error").textContent = error.message;
    }
  }
  function bondExample() {
    P = make("sieve");
    linkCourse();
    const q = make("sieve", true);
    for (const [sample, size, title] of [
      [P, 1600, "Umpan"],
      [q, 100, "Produk"],
    ]) {
      sample.name = title + " · penggerusan Bond";
      sample.rows = [
        [size * 2, 25],
        [size, 75],
        [size / 2, 250],
        ["Pan", 150],
      ];
    }
    q.demo = true;
    P.snapshot = q;
    P.bond = {
      version: 1,
      mode: "paired",
      wi: "12",
      source: "Data contoh · Wi simulasi",
      mass: "10",
      manual: "",
      pSource: "",
      same: true,
    };
    P.step = 4;
    P.comparison = true;
    navigate("work");
    bondCalculate();
  }

  function includeReference() {
    return P.bond ? P.bond.mode === "paired" : P.comparison && !comparisonIssue(P, refP());
  }
  function revisionLabel(value) {
    const date = new Date(value);
    return Number.isFinite(date.getTime())
      ? date.toLocaleString("id-ID", { dateStyle: "medium", timeStyle: "short" })
      : unavailable;
  }
  function reportSheet(printing = false) {
    const m = moduleFor(P),
      d = calc(P),
      q = includeReference() ? refP() : null;
    return `<article class="sheet stack"><div class="between">${logo}<span class="mono">Laporan praktikum</span></div><div><h1>${esc(P.name)}</h1><p>${esc(P.course)} · ${esc(P.date)} · ${esc(P.code)}</p></div><div class="small">${m.title} · ${esc(P.source)}${m.params.map(([name], i) => " · " + name + " " + fmt(num(P.params[i]), 6)).join("")}</div>
 <p class="small">${P.curriculum ? esc(P.curriculum.campus) + " " + esc(P.curriculum.code) + " · " : ""}${P.origin ? esc(P.origin) + " · " : ""}${revisionLabel(P.editedAt || P.date)}${P.k === "grade" ? " · Basis kering · " + esc(P.assay?.element || "Unsur tidak tercatat") : ""}${P.imported?.units?.some(Boolean) ? " · Satuan asal " + esc(P.imported.units.filter(Boolean).join(", ")) : ""}</p>
 ${warning(P)}<div class="triple">${m.metrics.map(([l], i) => `<div><div class="mono">${l}</div>${metric(P.k, d.vals[i], i)}</div>`).join("")}</div>
 ${extraResults(P, d)}
 ${d.interpretation ? `<p>${esc(d.interpretation)}</p>` : ""}
 ${P.chart ? `<figure><h3>${m.textCols ? "Ringkasan entri" : "Grafik pengujian"}</h3>${graph(P, q, printing)}${legend(P, q)}</figure>` : ""}
 ${P.method ? `<div><h3>${m.textCols ? "Cara pemeriksaan" : "Metode perhitungan"}</h3><p>${d.method}</p>${d.traces.map((t, i) => `<p class="small">${m.metrics[i][0]} · ${t}</p>`).join("")}</div>` : ""}
 ${P.table ? m.entry ? worksheetReview(P, d, false) : `<div class="stack"><h3>${m.textCols ? "Entri dokumen" : "Hasil pengujian"} · ${esc(P.code)}</h3>${table(d.head, d.rows)}</div>` : ""}
 ${
   q
     ? `<div class="stack"><h3>Pembanding · ${esc(q.name)}</h3><p>${esc(q.code)} · ${esc(q.source)} · ${esc(q.date)}${q.origin ? " · " + esc(q.origin) : ""}${moduleFor(
         q,
       )
         .params.map(([l], i) => " · " + l + " " + fmt(num(q.params[i]), 6))
         .join("")}</p>${warning(q)}${extraResults(q, calc(q))}${comparisonTable(P, q)}</div>`
     : ""
 }
 ${bondSummary()}
 ${P.note.trim() ? `<div><h3>Catatan interpretasi</h3><p>${esc(P.note)}</p></div>` : ""}
 <div class="small">ThermoForge Lab · Analisis pendidikan · Periksa hasil sebelum digunakan.</div></article>`;
  }
  function report() {
    return `<div class="split"><div class="stack" id="tf-paper">${reportSheet()}</div><div class="stack print-hide">${panel(
      `<h2>Isi laporan</h2>${[
        ["chart", "Grafik"],
        ["method", moduleFor(P).textCols ? "Cara pemeriksaan" : "Metode perhitungan"],
        ["table", commonCatalog[P.k] ? "Rincian entri" : "Tabel hasil"],
        ...(P.bond || comparisonIssue(P, refP())
          ? []
          : [["comparison", "Perbandingan sampel"]]),
      ]
        .map(
          ([k, l]) =>
            `<label class="check"><input type="checkbox" data-k="${k}" ${P[k] ? "checked" : ""}>${l}</label>`,
        )
        .join(
          "",
        )}${line}${btn("pdf", "Cetak / Simpan PDF", "file", "btn accent")}<p class="small">Pilih “Simpan sebagai PDF” di dialog cetak browser. Nonaktifkan header dan footer agar hasil lebih rapi.</p>`,
    )}${panel(`<h3>Unduh hasil terpisah</h3>${commonCatalog[P.k] ? btn("outline","Catatan TXT","download") : ""}${btn("csv", "Tabel hasil CSV", "download")}${btn("png", "Grafik PNG", "chart")}<p class="small">CSV memuat seluruh baris sampel utama. PNG mengikuti pilihan perbandingan.</p>`)}</div></div>`;
  }
  function work() {
    const i = P.step;
    return `<div class="between toolbar"><div>${btn("projects", "Proyek saya", "back", "link muted")}<h1>${esc(P.name) || "Proyek baru"}</h1></div><div class="cluster"><span class="tag">${moduleFor(P).name} · ${esc(P.code)}</span>${data.cloud ? `<small id="tf-cloud-status" class="muted">${esc(statusText)}</small>` : ""}${btn("save", "Simpan", "save", "tool")}</div></div>
 <nav class="steps" aria-label="Tahap praktikum">${steps.map((s, k) => `<button class="step ${k < i ? "past" : k === i ? "here" : ""}" data-act="step:${k}" ${k === i ? 'aria-current="step"' : ""} aria-label="Tahap ${k + 1} ${s}"><em>${k < i ? ic("ok", 14) : k + 1}</em>${s}</button>`).join("")}</nav>
 ${[setup, dataPage, validation, results, compare, report][i]()}
 <div class="between bottom print-hide">${btn(i ? "step:" + (i - 1) : "home", i ? "Kembali" : "Beranda", "back", "btn plain muted")}<div class="cluster">${i === 3 ? btn("step:5", "Ke laporan", "", "btn aux2") : ""}${btn(i === 5 ? "finish" : "step:" + (i + 1), ["Input data", "Validasi data", "Jalankan analisis", "Bandingkan sampel", "Siapkan laporan", "Selesai"][i], "", "btn accent", i === 5 ? "ok" : "next")}</div></div>${foot()}`;
  }
  function render() {
    root.classList.toggle("dark", db.dark);
    if (!loaded) {
      page.innerHTML = `<main class="wrap">${foot()}</main>`;
      return;
    }
    const prompt =
      legacy.length && ["home", "projects"].includes(view)
        ? `<div class="callout orange between"><span>Ada ${legacy.length} proyek lama di browser ini. Salin ke akun Supabase untuk membukanya di perangkat lain.</span>${btn("migrate", "Impor proyek lama", "upload", "btn")}</div>`
        : "";
    page.innerHTML =
      header() +
      `<main class="wrap">${prompt}${{ home, projects, library, work, courses }[view]()}</main>`;
  }
  function go(step) {
    let c = check(P);
    if (!paramsOk(P)) {
      if (P.step !== 0) {
        P.step = 0;
        render();
      }
      let err = Q("#tf-field-err");
      err.hidden = false;
      err.textContent =
        experimentParams(P, P.params.map(num)) ||
        "Periksa nama proyek, kode sampel, tanggal dan parameter uji.";
      return;
    }
    if (step >= 3 && (!c.ok || (c.warn && !P.why.trim()))) {
      P.step = 2;
      render();
      Q("#tf-err").textContent = c.ok
        ? "Tambahkan catatan selisih untuk melanjutkan."
        : "Perbaiki data sebelum menganalisis.";
      return;
    }
    if (step === 5 && P.bond && (!P.bond.saved || P.bond.saved.feed !== sieveRevision(P))) {
      P.step = 4;
      render();
      Q("#bond-error").textContent =
        "Periksa sumber dan hitung ulang energi atau lepas analisis sebelum membuat laporan.";
      Q("#bond-error").scrollIntoView({ block: "center" });
      return;
    }
    P.step = step;
    save();
    navigate("work");
    if (step === 1) {
      markErrors();
      Q('[data-cell][aria-invalid="true"]')?.focus({ preventScroll: true });
    }
  }
  function markErrors(editedCell) {
    const errors = check(P);
    const inputs = editedCell && P.k !== "grade" ? [editedCell] : A("[data-cell]");
    for (const cell of inputs) {
      const [i, j] = cell.dataset.cell.split(",").map(Number);
      const n = errors.r[i][j];
      const signed =
        moduleFor(P).signed?.includes(j) ||
        { heat: 1, stats: 1, calibration: 1, arrhenius: 0 }[P.k] === j;
      const invalid = moduleFor(P).textCols?.includes(j) ? !validTextCell(n) :
        !(P.k === "heat" && j === 2 && n === null) &&
        (!Number.isFinite(n) ||
          (n < 0 && !signed) ||
          Math.abs(n) > 1e10 ||
          (P.k === "grade" &&
            (j === 1
              ? n <= 0 || (i === 1 && n >= errors.r[0][1])
              : n > 100 ||
                (!i && n <= 0) ||
                (i === 1 &&
                  errors.list.some((x) => x.title === "Konservasi logam" && !x.ok)))));
      cell.setAttribute("aria-invalid", invalid);
      cell.setAttribute("aria-describedby", (moduleFor(P).choices?.[j] ? "tf-choice-" + i + " " : "") + "tf-data-info");
    }
  }
  function mapDialog(hasHeader) {
    const m = moduleFor(P),
      a = importData.data,
      h = a[0];
    if (h.length < m.cols.length || h.length > 50 || a.length < 1)
      throw Error("Periksa jumlah kolom dan baris.");
    if (a.length === 1) hasHeader = false;
    const opts = hasHeader ? h : h.map((_, i) => "Kolom " + (i + 1));
    const pattern = {
      sieve: [/bukaan|aperture|ukuran|size/i, /massa|mass|berat/i],
      grade: [/produk|aliran|stream/i, /massa|berat|mass/i, /kadar|grade|assay/i],
      corrosion: [/waktu|durasi|time/i, /massa|berat|loss/i],
      tensile: [/panjang|elong|displ/i, /beban|force|load/i],
    }[P.k];
    popup(
      "Pemetaan kolom",
      `<div class="stack"><p>${esc(importData.name)} · ${a.length - (hasHeader ? 1 : 0)} baris</p><label class="check"><input type="checkbox" id="tf-hdr" ${a.length === 1 ? "disabled" : ""} ${hasHeader ? "checked" : ""}>Baris pertama berisi judul kolom</label>
 ${m.cols
   .map((l, j) => {
     let match = opts.findIndex((x) =>
       pattern ? pattern[j].test(x) : String(x).trim().toLowerCase() === l.toLowerCase(),
     );
     const unit = headerUnit(opts[match < 0 ? j : match], m.units[j]);
     return `<div class="row"><label class="field" style="flex:1;min-width:0">${l}<select data-map="${j}">${opts.map((o, i) => `<option value="${i}" ${i === (match < 0 ? j : match) ? "selected" : ""}>${esc(o)} · ${esc(a[hasHeader ? 1 : 0][i])}</option>`).join("")}</select></label>${m.units[j].length ? `<label class="field">Satuan asal<select id="tf-unit-${j}">${P.k === "grade" ? '<option value="">Pilih…</option>' : ""}${m.units[j].map((u) => `<option ${u === unit ? "selected" : ""}>${u}</option>`).join("")}</select></label>` : ""}</div>`;
   })
   .join(
     "",
   )}<p class="small">Impor mengganti tabel kerja. ${P.k === "grade" ? "Urutkan Umpan lalu Konsentrat." : P.k === "sieve" ? "Gunakan Pan atau 0 di baris terakhir." : ""}</p><div class="bad small" id="tf-map-err" role="alert"></div>${btn("mapped", "Impor ke tabel", "", "btn accent", "next")}</div>`,
    );
  }
  async function openBook(file) {
    sourceSheet = await readBook(file);
    popup(
      "Pilih lembar Excel",
      '<div class="stack"><label class="field">Lembar kerja<select id="tf-sheet">' +
        sourceSheet.sheets
          .map((s, i) => '<option value="' + i + '">' + esc(s.label) + "</option>")
          .join("") +
        '</select></label><label class="field">Mulai dari baris terisi ke-<input type="number" min="1" step="1" value="1" id="tf-start"></label><p class="small">Gunakan tabel sederhana hingga 1.000 pengukuran. Baris kosong dilewati. Rumus dibaca sebagai nilai terakhir yang tersimpan.</p><div role="alert" class="small bad" id="tf-import-err"></div>' +
        btn("readBook", "Petakan kolom", "", "btn accent", "next") +
        "</div>",
    );
  }
  async function chooseSheet() {
    try {
      const i = +Q("#tf-sheet").value,
        k = +Q("#tf-start").value;
      if (!Number.isInteger(k) || k < 1) throw Error("Masukkan nomor baris positif.");
      const data = (await sourceSheet.load(i)).slice(k - 1);
      if (data.length < 1 || data.length > 1001)
        throw Error("Pilih tabel dengan 1–1.000 baris pengukuran.");
      importData = { data, name: "Excel · " + sourceSheet.sheets[i].label };
      mapDialog(hasImportHeader(data));
    } catch (e) {
      Q("#tf-import-err").textContent = e.message;
    }
  }
  function parse(s, name) {
    try {
      if (s.length > 600000) throw Error("Batas ukuran teks 600 KB.");
      importData = { data: splitCSV(s, moduleFor(P).cols.length === 1), name };
      mapDialog(hasImportHeader(importData.data));
    } catch (e) {
      const el = Q("#tf-import-err");
      if (el) el.textContent = e.message;
      else toast(e.message);
    }
  }
  function mapped() {
    const m = moduleFor(P),
      idx = A("[data-map]").map((x) => +x.value),
      err = Q("#tf-map-err");
    if (new Set(idx).size !== idx.length) {
      err.textContent = "Pilih kolom yang berbeda untuk setiap variabel.";
      return;
    }
    const headers = idx.map((col) => (Q("#tf-hdr").checked ? importData.data[0][col] : ""));
    const units = idx.map((_, j) => Q("#tf-unit-" + j)?.value || "");
    if (
      experiments[P.k] &&
      headers.some((header, j) => {
        const found = header.trim().match(/\(([^()]+)\)$/u)?.[1];
        return units[j] && found && found !== units[j];
      })
    ) {
      err.textContent =
        "Satuan judul kolom berbeda dari templat. Konversikan data sebelum mengimpor.";
      return;
    }
    if (P.k === "grade") {
      const msg = gradeImportError(headers, P.assay?.element, units[1], units[2]);
      if (msg) {
        err.textContent = msg;
        return;
      }
      if (importData.data.some((row) => row.some((v) => /^(wet|basah|wmt)$/i.test(v.trim())))) {
        err.textContent = "Basis basah tidak dapat digabungkan dengan basis kering.";
        return;
      }
    }
    const rows = importData.data.slice(Q("#tf-hdr").checked ? 1 : 0).map((a) =>
      idx.map((col, j) => {
        let x = a[col] ?? "",
          u = Q("#tf-unit-" + j)?.value,
          base = m.units[j][0];
        if (!u || !isFinite(num(x))) return x;
        if (P.k === "grade" && j === 2) return percent(x, u);
        let mul =
          u === base
            ? 1
            : {
                µm: 0.001,
                mm: 1000,
                g: base === "mg" ? 1000 : 0.001,
                kg: 1000,
                t: 1000,
                mg: 0.001,
                menit: 1 / 60,
                N: 0.001,
              }[u];
        const converted = num(x) * mul;
        return Number.isFinite(converted) ? converted : "Di luar rentang";
      }),
    );
    if (
      rows.length < (m.min || 2) ||
      rows.length > (m.max || 1000) ||
      (P.k === "grade" &&
        (rows.length !== 2 ||
          !/^umpan$/i.test(rows[0][0]) ||
          !/^konsentrat$/i.test(rows[1][0])))
    ) {
      err.textContent =
        P.k === "grade"
          ? "Perlu dua baris berurutan berlabel Umpan dan Konsentrat."
          : m.max === 1
            ? "Gunakan satu garis ikat per proyek."
            : `Gunakan ${m.min || 2}–1.000 baris.`;
      return;
    }
    if (P.k === "sieve") {
      if (!/^pan$/i.test(rows.at(-1)[0]) && num(rows.at(-1)[0]) !== 0) {
        err.textContent = "Kolom bukaan harus diakhiri Pan atau 0.";
        return;
      }
      rows.at(-1)[0] = "Pan";
    }
    if (m.optional) {
      for (const row of rows)
        for (const j of m.optional) if (!String(row[j]).trim()) row[j] = "-";
    }
    if (m.textCols && rows.some(row => m.textCols.some(j => row[j].length > 240))) {
      err.textContent = "Gunakan maksimal 240 karakter per sel teks.";
      return;
    }
    if (P.k === "fieldbook" && rows.some(row=>row.some((v,j)=>!fieldEntryAllowed(v,j)))) {
      err.textContent = "Hapus kontak, tautan, nomor identitas dan isi Bukti hanya dengan sidik atau tanda minus.";
      return;
    }
    P.imported = {
      version: 1,
      units,
      headers: P.k === "fieldbook" || commonCatalog[P.k] ? [] : headers.map((h) => String(h).slice(0, 100)),
      at: new Date().toISOString(),
    };
    P.rows = rows;
    // A simulated tie line or coupon description is not a source for a file.
    if (P.k !== "convert" && moduleFor(P).fields?.length && P.source.startsWith("Data contoh")) {
      const demo = make(P.k);
      for (const [key] of moduleFor(P).fields)
        if (P.context[key] === demo.context[key]) P.context[key] = "";
    }
    if (P.k === "phase" && P.origin === make("phase").origin) P.origin = "";
    if (
      P.k === "corrosion" &&
      P.conditions === make("corrosion").conditions &&
      P.source.startsWith("Data contoh")
    )
      P.conditions = "";
    P.source = P.k === "fieldbook" || commonCatalog[P.k] ? "Impor catatan" : importData.name;
    sourceSheet = null;
    importData = null;
    P.why = "";
    P.note = "";
    save();
    dlg.close();
    render();
    markErrors();
    if (!paramsOk(P)) {
      go(0);
      (Q('[data-k^="ctx-"]') || Q('[data-k="origin"]'))?.focus();
      toast("Data diimpor. Lengkapi sumber dan parameter proyek.");
    } else toast("Data diimpor. Periksa satuan dan nilai.");
  }
  function download(blob, filename) {
    const url = URL.createObjectURL(blob),
      link = document.createElement("a");
    link.href = url;
    link.download = filename;
    root.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }
  function csv(data, filename) {
    const body = labCSV(data);
    download(
      new Blob([String.fromCharCode(65279), body], { type: "text/csv;charset=utf-8" }),
      filename + ".csv",
    );
  }
  function exportRows() {
    const d = calc(P);
    const rows = [
      d.head,
      ...d.rows,
      [],
      ["Proyek", P.name],
      ["Kode", P.code],
      ["Mata kuliah", P.course],
      ["Sumber", P.source],
      ["Revisi", P.editedAt || P.date],
    ];
    if (P.origin) rows.push(["Referensi data", P.origin]);
    if (P.curriculum)
      rows.push([
        "Kurikulum",
        P.curriculum.campus,
        P.curriculum.year,
        P.curriculum.code,
        P.curriculum.name,
      ]);
    if (P.imported?.units.some(Boolean)) rows.push(["Satuan asal", ...P.imported.units]);
    if (P.k === "grade")
      rows.push(["Unsur", P.assay?.element || "Tidak tercatat"], ["Basis", "Kering"]);
    for (const [i, [label, unit]] of moduleFor(P).metrics.entries()) {
      rows.push([
        label,
        d.vals[i] ?? unavailable,
        unit || P.unit || "",
        d.traces[i].replaceAll("<br>", " ").replaceAll("<sup>", "^(").replaceAll("</sup>", ")"),
      ]);
    }
    rows.push(
      ...moduleFor(P).params.map(([l], i) => [l, num(P.params[i])]),
      ...detailsFor(P, d),
      ["Metode", d.method],
    );
    if (d.notice) rows.push(["Peringatan", d.notice]);
    if (d.interpretation) rows.push(["Batas interpretasi", d.interpretation]);
    if (d.additional) rows.push([d.additional.title], d.additional.head, ...d.additional.rows);
    if (d.c.warn) rows.push(["Selisih massa (g)", d.c.diff, P.why]);
    if (includeReference()) {
      const q = refP(),
        e = calc(q);
      rows.push(
        [],
        ["Pembanding", q.name, q.code, q.source, q.editedAt || q.date],
        ...(q.origin ? [["Referensi pembanding", q.origin]] : []),
        ...moduleFor(q).params.map(([l], i) => [l, num(q.params[i])]),
        ...moduleFor(q).metrics.map(([l, u], i) => [l, e.vals[i] ?? unavailable, u || q.unit || ""]),
        ...detailsFor(q, e),
        ...(e.notice ? [["Peringatan pembanding", e.notice]] : []),
        e.head,
        ...e.rows,
        ...(e.additional ? [e.additional.head, ...e.additional.rows] : []),
      );
      if (e.c.warn) rows.push(["Selisih massa (g)", e.c.diff, q.why]);
      if (P.k === "grade") {
        const comparison = gradeComparison(P, q);
        if (comparison.differentFeed) rows.push(["Massa atau kadar umpan berbeda"]);
        rows.push(
          ["Parameter", "Awal", "Pembanding", "Selisih", "Satuan selisih"],
          ...comparison.rows,
        );
      }
    }
    if (P.bond?.saved) {
      const b = P.bond;
      if (staleBond()) rows.push(["Sumber berubah · hasil arsip"]);
      if (
        b.saved.feed === sieveRevision(P) &&
        (b.mode === "manual" || b.saved.product === sieveRevision(refP()))
      ) {
        let v;
        try {
          v = bondValues();
        } catch {
          return '<p class="callout warn">Hitung ulang energi Bond dengan data yang valid.</p>';
        }
        rows.push(
          [],
          ["Bond", "W = 10 × Wi × (1/√P80 − 1/√F80)", b.saved.at],
          ["F80 (µm)", v.f, P.name],
          ["P80 (µm)", v.p, b.mode === "manual" ? b.pSource : refP().name],
          ["Wi (kWh/t)", v.wi, b.source],
          ["Energi spesifik (kWh/t)", v.energy],
        );
        if (v.total !== null)
          rows.push(["Tonase (t)", num(b.mass)], ["Energi total (kWh)", v.total]);
      }
    }
    if (P.note.trim()) rows.push(["Interpretasi", P.note]);
    return rows;
  }

  function png() {
    const q =
      (P.step === 4 && P.bond?.mode !== "manual" && !comparisonIssue(P, refP())) ||
      (P.step === 5 && includeReference())
        ? refP()
        : null;
    const ar = graph(P, q, true).replace("<svg ", '<svg width="1920" height="888" ');
    const url = URL.createObjectURL(new Blob([ar], { type: "image/svg+xml" })),
      im = new Image(),
      canvas = document.createElement("canvas");
    canvas.width = 1920;
    canvas.height = 1220;
    const ctx = canvas.getContext("2d");
    im.onload = () => {
      ctx.fillStyle = "white";
      ctx.fillRect(0, 0, 1920, 1220);
      ctx.fillStyle = "#222733";
      ctx.font = "bold 48px system-ui";
      ctx.fillText(moduleFor(P).title, 80, 82);
      ctx.drawImage(im, 55, 122, 1810, 836);
      ctx.font = "37px system-ui";
      [P, q].forEach((v, i) => {
        if (!v) return;
        ctx.fillStyle = i ? "#3176b9" : "#eb5a14";
        ctx.fillRect(87, 1022 + i * 68, 54, 9);
        ctx.fillStyle = "#222733";
        ctx.fillText(
          v.code + " · " + v.name + seriesSuffix(v) + (v.k === "composite" ? " · Voigt" : ""),
          164,
          1039 + i * 68,
          1660,
        );
      });
      if (!q) {
        (calc(P).lines || []).forEach((l, i) => {
          ctx.fillStyle = i ? "#189683" : "#3176b9";
          ctx.fillRect(87, 1090 + i * 68, 54, 9);
          ctx.fillStyle = "#222733";
          ctx.fillText(l.label, 164, 1107 + i * 68, 1660);
        });
      }
      URL.revokeObjectURL(url);
      canvas.toBlob((blob) => {
        if (blob) download(blob, P.k + "-grafik.png");
        else toast("Gagal menyiapkan grafik.");
      });
    };
    im.onerror = () => toast("Browser tidak dapat mengekspor grafik.");
    im.src = url;
  }

  function clearRows() {
    const m = moduleFor(P);
    if (experiments[P.k])
      return Array.from({ length: m.max === 1 || m.textCols ? 1 : Math.max(3, m.min) }, () =>
        emptyLabRow(m),
      );
    return P.k === "grade"
      ? [
          ["Umpan", "", ""],
          ["Konsentrat", "", ""],
        ]
      : P.k === "sieve"
        ? [
            ["", ""],
            ["", ""],
            ["", ""],
            ["Pan", ""],
          ]
        : [
            ["", ""],
            ["", ""],
            ["", ""],
          ];
  }
  function confirmBox(title, txt, a, ct = "Lanjutkan") {
    popup(
      title,
      `<div class="stack"><p>${txt}</p><div class="row push">${btn("dismiss", "Batal")}${btn(a, ct, "", "btn accent")}</div></div>`,
    );
  }
  function actions(act) {
    const [a, b] = act.split(":");
    if (
      ["home", "projects", "library", "start", "open", "quick"].includes(a) &&
      view === "work" &&
      P
    ) {
      if (
        paramsOk(P) &&
        (!P.draft || P.source !== "Data contoh" || P.name !== moduleFor(P).base)
      )
        save();
      else if (!paramsOk(P) && !dlg.open) {
        confirmBox(
          "Tinggalkan proyek?",
          "Isian yang belum valid akan hilang.",
          "leave:" + a + "~" + (b || ""),
          "Tinggalkan",
        );
        return;
      }
    }
    switch (a) {
      case "outline":
        if (commonCatalog[P.k] && check(P).ok) worksheetText(P);
        break;
      case "revise": {
        const row = P.rows[+b], m = moduleFor(P);
        const j = m.optional.find(j => row[j] === "-") ?? (P.k === "outreach" ? 3 : m.textCols[0]);
        go(1);
        Q(`[data-cell="${b},${j}"]`)?.focus();
        break;
      }
      case "retry":
        syncClient.sync();
        break;
      case "migrate":
        for (const item of legacy.splice(0)) {
          if (db.projects.some((p) => p.id === item.id)) continue;
          db.projects.unshift(item);
          store(item.id);
        }
        render();
        break;
      case "leave":
        P = null;
        actions(b.replace("~", ":"));
        break;
      case "dismiss":
        dlg.close();
        break;
      case "course": {
        const [index, k] = b.split("~");
        chosen = Number(index);
        selected = k;
        navigate("home");
        break;
      }
      case "resetCourses":
        search = { query: "", school: "", term: "", page: 0 };
        navigate("courses");
        break;
      case "prevCourses":
      case "nextCourses":
        search.page += a === "nextCourses" ? 1 : -1;
        navigate("courses");
        break;
      case "courses":
        navigate("courses");
        Q("#tf-query").focus({ preventScroll: true });
        break;
      case "home":
        chosen = null;
        navigate(a);
        break;
      case "projects":
      case "library":
        navigate(a);
        break;
      case "new":
        popup("Pilih modul praktikum", moduleFinder(true));
        dlg.querySelector('[data-find="query"]').focus({ preventScroll: true });
        break;
      case "resetModules":
        filterModules((dlg.open ? dlg : page).querySelector(".module-finder"), true);
        break;
      case "bondExample":
        bondExample();
        break;
      case "bondStart":
        P.bond = {
          version: 1,
          mode: !P.snapshot && !P.source.startsWith("Data contoh") ? "manual" : "paired",
          wi: "",
          source: "",
          manual: "",
          pSource: "",
          mass: "",
          same: false,
        };
        P.comparison = P.bond.mode === "paired";
        save();
        render();
        break;
      case "bondMode":
        if (b !== P.bond.mode) {
          P.bond.mode = b;
          P.bond.same = false;
          delete P.bond.saved;
          P.comparison = b === "paired";
          save();
          render();
        }
        break;
      case "bondOff":
        confirmBox(
          "Lepas analisis Bond?",
          "Hasil dan masukan Bond akan dihapus dari proyek ini. Kurva ayakan tetap tersimpan.",
          "removeBond",
          "Lepas",
        );
        break;
      case "removeBond":
        delete P.bond;
        dlg.close();
        save();
        render();
        break;
      case "bondCalc":
        bondCalculate();
        break;
      case "start":
        start(b);
        break;
      case "family":
        if (!families[b][1].includes(selected)) {
          chosen = null;
          selected = families[b][1][0];
          render();
          Q('[data-act="family:' + b + '"]').focus({ preventScroll: true });
        }
        break;
      case "select":
        if (selected !== b) chosen = null;
        selected = b;
        render();
        Q('[data-act="select:' + b + '"]').focus({ preventScroll: true });
        break;
      case "own":
        start(b);
        actions("replace:empty");
        break;
      case "quick":
        start(selected, true);
        break;
      case "open":
        openP(b);
        break;
      case "save":
        if (!paramsOk(P)) {
          go(0);
          break;
        }
        save();
        toast(
          data.cloud
            ? statusText
            : canSave
              ? "Proyek disimpan di browser ini."
              : "Proyek disimpan untuk sesi ini.",
        );
        break;
      case "more": {
        const p = db.projects.find((x) => x.id === b);
        popup(
          esc(p.name),
          `<div class="stack">${btn("open:" + b, "Buka proyek", "folder")}${moduleFor(p).legacyOnly ? "" : btn("dup:" + b, "Duplikat proyek", "copy")}${btn("delete:" + b, data.cloud ? "Hapus dari akun" : "Hapus dari perangkat", "bin", "btn bad")}</div>`,
        );
        break;
      }
      case "dup": {
        const p = clone(db.projects.find((x) => x.id === b));
        if (moduleFor(p).legacyOnly) break;
        p.id = id();
        p.name = p.name + " (salinan)";
        p.step = 0;
        db.projects.unshift(p);
        store(p.id);
        openP(p.id);
        break;
      }
      case "delete":
        confirmBox(
          "Hapus proyek?",
          data.cloud
            ? "Proyek akan dihapus dari akun dan semua perangkat setelah sinkronisasi."
            : "Proyek ini akan dihapus dari daftar di perangkat ini.",
          "erase:" + b,
          "Hapus",
        );
        break;
      case "erase":
        db.projects = db.projects.filter((x) => x.id !== b);
        store(b);
        dlg.close();
        render();
        toast(data.cloud ? statusText : "Proyek dihapus.");
        break;
      case "help":
        popup(
          "Panduan praktikum",
          `<div class="stack">${steps.map((x, i) => `<div class="tick"><span class="mono">0${i + 1}</span><div><b>${x}</b><p>${["Pilih modul dan isi data sampel. Gunakan data contoh jika baru mencoba.", "Edit tabel, unggah Excel atau CSV, atau tempel data langsung.", "Periksa kesalahan. Catat selisih massa sebelum melanjutkan.", "Pilih kartu parameter untuk melihat rumus dan hasilnya.", "Bandingkan dengan contoh atau proyek lain dari modul yang sama.", "Pilih isi laporan. Cetak sebagai PDF atau unduh CSV dan PNG."][i]}</p></div></div>`).join("")}${btn("dismiss", "Mengerti", "", "btn accent")}</div>`,
        );
        break;
      case "step":
        go(+b);
        break;
      case "example":
      case "empty":
      case "restore":
      case "clear": {
        const ex = a === "example" || a === "restore";
        if (
          (a === "example" && P.source === "Data contoh") ||
          (a === "empty" && !P.source.startsWith("Data contoh"))
        )
          break;
        if (a === "empty" && P.source === "Data contoh") {
          actions("replace:empty");
          break;
        }
        confirmBox(
          ex ? "Gunakan data contoh?" : "Kosongkan tabel?",
          ex
            ? "Tabel dan parameter akan diganti dengan data simulasi modul ini."
            : "Semua pengukuran pada tabel kerja ini akan dikosongkan.",
          ex ? "replace:example" : "replace:empty",
          ex ? "Muat contoh" : "Kosongkan",
        );
        break;
      }
      case "dropPhoto":
        delete P.evidence;
        save();
        render();
        break;
      case "replace": {
        if (dlg.open) dlg.close();
        P.why = "";
        P.note = "";
        delete P.imported;
        let orig = make(instrument(P));
        if (orig.context) {
          if (b === "example") {
            P.context = orig.context;
            delete P.evidence;
          } else if (P.k !== "convert" && P.step === 0 && P.source.startsWith("Data contoh")) {
            for (const key of Object.keys(orig.context))
              if (P.context[key] === orig.context[key]) P.context[key] = "";
          }
        }
        for (const key of ["origin", "rateModel", "unit", "conditions"]) {
          if (key in orig) {
            if (b === "example") P[key] = orig[key];
            else if (P.source.startsWith("Data contoh") && P[key] === orig[key]) P[key] = "";
          }
        }
        if (b === "example" && P.k === "tensile") {
          P.elasticStart = "1";
          P.elasticEnd = "3";
        }
        if (b === "example") {
          P.source = "Data contoh";
          P.rows = orig.rows;
          P.params = orig.params;
          if (P.name === moduleFor(P).name + " · " + P.code) P.name = orig.name;
        } else {
          P.source = "Manual";
          P.rows = clearRows();
          if (P.name === orig.name) P.name = moduleFor(P).name + " · " + P.code;
        }
        render();
        break;
      }
      case "add":
        if (P.k === "phase") break;
        if (P.rows.length >= 1000) {
          toast("Batas tabel 1.000 baris.");
          break;
        }
        P.rows.splice(
          P.rows.length - (P.k === "sieve" ? 1 : 0),
          0,
          emptyLabRow(moduleFor(P)),
        );
        edited();
        render();
        Q('[data-cell="' + (P.rows.length - (P.k === "sieve" ? 2 : 1)) + ',0"]').focus();
        break;
      case "remove":
        P.rows.splice(+b, 1);
        edited();
        render();
        break;
      case "upload":
      case "paste":
        popup(
          a === "paste" ? "Tempel data dari spreadsheet" : "Unggah data",
          `<div class="stack"><p>${moduleFor(P).cols.join(" · ")}</p>${a === "paste" ? `<label class="field">Salin tabel beserta judul kolom jika ada<textarea id="tf-paste" rows="7" placeholder="Tempel data di sini…"></textarea></label>` : '<label class="field">Berkas Excel (.xlsx), CSV atau TSV<input id="tf-file" type="file" accept=".xlsx,.csv,.tsv,.txt"></label>'}<p class="small">Untuk berkas teks, gunakan tab, titik koma atau koma sebagai pemisah kolom. Untuk desimal koma, gunakan tab atau titik koma. Tulis angka tanpa pemisah ribuan.</p><div class="small bad" id="tf-import-err" role="alert"></div>${a === "paste" ? btn("read", "Petakan kolom", "", "btn accent", "next") : btn("template:" + instrument(P), "Unduh templat CSV", "download")}</div>`,
        );
        break;
      case "read":
        parse(Q("#tf-paste").value, "Tempel tabel");
        break;
      case "readBook":
        chooseSheet();
        break;
      case "mapped":
        mapped();
        break;
      case "template":
        const model = templateModel(b);
        csv([model.cols, ...model.rows], b + "-contoh");
        break;
      case "metric":
        P.metric = +b;
        render();
        break;
      case "log":
      case "linear":
        P.log = a === "log";
        render();
        break;
      case "png":
        png();
        break;
      case "csv": {
        csv(exportRows(), instrument(P) + "-hasil");
        break;
      }
      case "pdf":
        save();
        printReport();
        break;
      case "finish":
        save();
        popup(
          "Praktikum selesai",
          `<div class="end"><div class="checkmark">${ic("ok", 32)}</div><h2>${esc(P.name)}</h2><p>${data.cloud ? `<span id="tf-finish-sync">${esc(statusText)}</span>` : canSave ? "Proyek disimpan di browser ini." : "Proyek tersimpan untuk sesi ini."} Buka kembali melalui Proyek saya.</p><div class="row">${btn("dismiss", "Lihat laporan")}${btn("home", "Ke beranda", "", "btn accent", "next")}</div></div>`,
        );
        break;
    }
  }
  function edited() {
    if (!P.source.endsWith(" · diedit")) P.source += " · diedit";
    P.why = "";
  }
  function filterProjects() {
    const q = Q("#tf-search").value.toLowerCase(),
      k = Q("#tf-filter").value;
    Q("#tf-list").innerHTML = projectList(
      db.projects.filter(
        (x) => (!k || instrument(x) === k) && (x.name + " " + x.code).toLowerCase().includes(q),
      ),
    );
  }
  const controller = new AbortController();
  function listen(type, handler) {
    root.addEventListener(type, handler, { signal: controller.signal });
  }
  listen("focusin", (e) => {
    if (e.target.matches("[data-reading]")) highlightReading(e.target);
  });
  listen("click", (e) => {
    if (e.target.matches("[data-reading]")) highlightReading(e.target);
    let el = e.target.closest("[data-act]");
    if (el && !el.disabled && root.contains(el)) {
      actions(el.dataset.act);
      if (
        view === "work" &&
        P &&
        paramsOk(P) &&
        ["add", "remove", "replace", "metric", "log", "linear"].includes(
          el.dataset.act.split(":")[0],
        )
      )
        save();
    }
  });
  listen("input", (e) => {
    let f = e.target,
      k = f.dataset.k;
    if (f.dataset.find) {
      filterModules(f.closest(".module-finder"));
      return;
    }
    if (["tf-query", "tf-school", "tf-term"].includes(f.id)) {
      search = {
        query: Q("#tf-query").value,
        school: Q("#tf-school").value,
        term: Q("#tf-term").value,
        page: 0,
      };
      Q("#tf-courses").innerHTML = courseList();
      return;
    }
    if (f.id === "tf-term-filter") {
      const needle = termKey(f.value);
      const result = Q("#tf-result-rows");
      result.open = true;
      for (const row of result.querySelectorAll("tbody tr"))
        row.hidden = ![row.cells[0],row.cells[1]].some(td=>termKey(td.textContent).includes(needle));
      return;
    }
    if (f.id === "tf-search") {
      filterProjects();
      return;
    }
    if (!P) return;
    if (f.dataset.bond) {
      P.bond[f.dataset.bond] = f.type === "checkbox" ? f.checked : f.value;
      delete P.bond.saved;
      Q(".bond-result").innerHTML = "";
      Q("#bond-error").textContent = "";
      return;
    }
    if (P.k === "fieldbook" && (f.dataset.cell || k) && !fieldEntryAllowed(f.value, Number(f.dataset.cell?.split(",")[1]))) {
      const [i,j] = (f.dataset.cell || "").split(",");
      f.value = k ? P[k] : P.rows[i][j];
      toast("Gunakan alias. Periksa kontak, tautan, nomor identitas dan kolom Bukti.");
      return;
    }
    if (f.dataset.cell) {
      let [i, j] = f.dataset.cell.split(",");
      const m = moduleFor(P);
      if (m.choices?.[j]) Q("#tf-choice-" + i).textContent = m.choices[j][num(f.value) - 1] || "";
      if (m.entry && f.tagName === "TEXTAREA")
        f.value = f.value.replace(/[\r\n\t]+/g, " ");
      P.rows[i][j] = m.optional?.includes(+j) && !f.value.trim() ? "-" :
        j === "2" && isGold(P) && Number.isFinite(num(f.value))
          ? percent(f.value, "g/t")
          : f.value;
      edited();
      Q("#tf-source").textContent = P.source;
      Q("#tf-data-info").innerHTML = dataInfo();
      markErrors(f);
    }
    if (k) {
      if (k === "ctx-pair" && P.k === "convert") {
        const old = P.context.pair;
        P.context.pair = f.value;
        if (P.name === make("convert").name || P.name === "Konversi " + old + " · A") {
          P.name = "Konversi " + f.value + " · A";
          Q('[data-k="name"]').value = P.name;
          Q(".toolbar h1").textContent = P.name;
        }
      } else if (k.startsWith("ctx-")) P.context[k.slice(4)] = f.value;
      else if (k.startsWith("param")) {
        P.params[+k.slice(5)] = f.value;
        P.why = "";
      } else P[k] = f.type === "checkbox" ? f.checked : f.value;
      if (k === "name") Q(".toolbar h1").textContent = P.name || "Proyek baru";
      if (k === "code") Q(".toolbar .tag").textContent = moduleFor(P).name + " · " + P.code;
      if (k === "why") Q("#tf-err").textContent = "";
      if (P.step === 5) Q("#tf-paper").innerHTML = reportSheet();
    }
  });
  listen("change", async (e) => {
    const f = e.target;
    if (f.id === "tf-pending") {
      for (const el of A(".record[data-pending]"))
        el.hidden = f.checked && el.dataset.pending === "false";
      return;
    }
    if (f.id === "tf-view-row") {
      Q(".sketch h3").textContent = moduleFor(P).name + " · baris " + (+f.value+1);
      Q(".tf-sketch").innerHTML = sketch(P.k,calc(P).rows[+f.value]);
      return;
    }
    if (f.id === "tf-observation") {
      Q("#tf-proof-status").textContent = "Periksa bukti untuk baris " + (+f.value + 1) + ".";
      Q("#tf-consent").checked = false;
      Q("#tf-proof").disabled = true;
    }
    if (f.id === "tf-consent") Q("#tf-proof").disabled = !f.checked;
    if (f.id === "tf-proof") {
      await fingerprint(f);
      return;
    }
    if (f.id === "tf-photo") {
      await attachPhoto(f);
      return;
    }
    if (f.id === "tf-family") {
      actions("family:" + f.value);
      Q("#tf-family")?.focus({ preventScroll: true });
      return;
    }
    if (f.dataset.map && Q("#tf-hdr").checked) {
      const j = +f.dataset.map,
        unit = Q("#tf-unit-" + j);
      if (unit)
        unit.value =
          headerUnit(importData.data[0][+f.value], moduleFor(P).units[j]) ||
          (P.k === "grade" ? "" : moduleFor(P).units[j][0]);
    }
    if (P?.step === 3 && ["elasticStart", "elasticEnd"].includes(f.dataset.k)) refreshElastic();
    if (f.id === "tf-filter") filterProjects();
    if (f.id === "tf-hdr") mapDialog(f.checked);
    if (f.id === "tf-file" && f.files[0]) {
      let file = f.files[0];
      if (file.name.toLowerCase().endsWith(".xlsx")) {
        try {
          if (file.size > 2500000) throw Error("Batas Excel 2,5 MB.");
          await openBook(file);
        } catch (e) {
          Q("#tf-import-err").textContent = "Periksa XLSX atau gunakan CSV. " + e.message;
        }
        return;
      }
      if (file.size > 600000) {
        Q("#tf-import-err").textContent = "Pilih berkas lebih kecil dari 600 KB.";
        return;
      }
      try {
        parse(await file.text(), "CSV · " + file.name.slice(0, 50));
      } catch {
        Q("#tf-import-err").textContent = "Berkas tidak dapat dibaca.";
      }
    }
    if (f.id === "tf-ref") {
      if (f.value === "snapshot") return;
      if (P.bond) {
        delete P.bond.saved;
        P.bond.same = false;
      }
      if (f.value === "example") delete P.snapshot;
      else {
        const p = clone(db.projects.find((x) => x.id === f.value));
        delete p.snapshot;
        delete p.bond;
        P.snapshot = p;
      }
      render();
    }
    if (
      view === "work" &&
      P &&
      paramsOk(P) &&
      (f.dataset.k || f.dataset.bond || f.dataset.cell || f.id === "tf-ref")
    )
      save();
  });

  // Print only the report, outside Streamlit's scrolling app shell.
  function printReport() {
    const frame = document.createElement("iframe");
    frame.title = "Cetak laporan";
    frame.style.cssText =
      "position:absolute;left:-10000px;top:0;width:800px;height:1px;border:0";
    root.append(frame);
    const doc = frame.contentDocument;
    doc.title = P.name;
    const style = doc.createElement("style");
    style.textContent = Array.from(
      parentElement.querySelectorAll("style"),
      (s) => s.textContent,
    ).join(nl);
    doc.head.append(style);
    const sheet = doc.createElement("div");
    sheet.id = "lab-tf";
    sheet.innerHTML = reportSheet(true);
    doc.body.append(sheet);
    frame.contentWindow.addEventListener(
      "afterprint",
      () => setTimeout(() => frame.remove(), 0),
      {
        once: true,
      },
    );
    frame.contentWindow.print();
  }
  let small = root.clientWidth < 580;
  const observer = new ResizeObserver(() => {
    const narrow = root.clientWidth < 580;
    if (small !== narrow) {
      small = narrow;
      if (view === "work" && [3, 4, 5].includes(P.step)) render();
    }
  });
  observer.observe(root);
  render();
  if (data.cloud) {
    syncClient = labCloud({
      cloud: data.cloud,
      newId: id,
      valid: storedProject,
      signal: controller.signal,
      status(text, failed = false) {
        statusText = text;
        retryable = failed;
        if (Q("#tf-sync")) Q("#tf-sync").innerHTML = syncText();
        if (Q("#tf-finish-sync")) Q("#tf-finish-sync").textContent = text;
        if (Q("#tf-cloud-status")) Q("#tf-cloud-status").textContent = text;
        if (
          !failed &&
          text === "Tersimpan di Supabase" &&
          !Q("#lab-toast").hidden &&
          Q("#lab-toast").textContent === "Menyimpan ke Supabase…"
        )
          toast(text);
      },
      receive(projects) {
        db.projects = projects;
        loaded = true;
        if (legacy.length) {
          const remaining = legacy.filter((x) => !projects.some((p) => p.id === x.id));
          legacy.splice(0, legacy.length, ...remaining);
        }
        render();
      },
      conflict(pid, remote, copy) {
        db.projects = [copy, remote, ...db.projects.filter((x) => x.id !== pid)].filter(
          Boolean,
        );
        if (P?.id === pid && copy) {
          P.id = copy.id;
          P.name = copy.name;
        }
        if (view !== "work") render();
        toast(
          copy
            ? "Ada perubahan di perangkat lain. Versimu tersimpan sebagai salinan."
            : "Proyek telah berubah di perangkat lain. Penghapusan dibatalkan.",
        );
      },
    });
    syncClient.sync();
  }
  function dispose() {
    observer.disconnect();
    controller.abort();
    clearTimeout(noticeTimer);
  }
  root.labWorkspace = {
    account: data.account,
    dispose,
    state: () => ({
      view,
      search,
      moduleFilter,
      chosen,
      project: P,
      selected,
      projects: db.projects,
      canSave,
    }),
  };
  return dispose;
}
