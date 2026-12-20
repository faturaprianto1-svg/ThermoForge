// A match indicates an available exercise, never completion of a whole course.
const activities = {
  math: ["convert", "calculus", "regression", "compute"],
  physics: ["work", "gas", "calorimetry", "convert"],
  essay: ["glossary", "references", "figures"],
  intern: ["fieldbook", "references", "figures"],
  drawing: ["drawing", "symbols"],
  water: ["water"],
  pitting: ["pitting"],
  fractions: ["fractions"],
  selectivity: ["selectivity"],
  biomaterial: ["sharing", "wear"],
  diversity: ["diversity"],
  marine: ["marine"],
  alloy: ["alloy"],
  rare: ["critical"],
  energy: ["battery"],
  engine: ["engine"],
  powder: ["powder"],
  high: ["scale"],
  electronic: ["resistivity"],
  magnetic: ["magnetic"],
  composite: ["composite"],
  ceramic: ["ceramic"],
  polymer: ["creep"],
  topics: ["xbar"],
  sieve: ["sieve", "gold", "grade"],
  ops: ["sieve"],
  intro: ["gold", "sieve", "grade", "corrosion", "tensile"],
  grade: ["gold", "grade"],
  float: ["gold", "grade"],
  rust: ["corrosion"],
  strength: ["tensile", "vickers"],
  character: ["vickers", "tensile"],
  hydro: ["leach", "electro"],
  phase: ["phase"],
  heat: ["heat", "vickers", "phase"],
  stats: ["stats", "calibration"],
  analytical: ["calibration", "stats"],
  kinetic: ["kinetics", "arrhenius"],
  power: ["electro"],
  basic: ["stats", "calibration"],
  chem: ["calibration", "leach"],
  thesis: ["stats"],
  compute: ["compute"],
  mineral: ["mineralogy", "sieve"],
  eco: ["footprint", "recycle"],
  industry: ["finance", "plant"],
  money: ["finance"],
  transport: ["flow", "thermal"],
  thermo: ["thermo"],
  pyro: ["furnace", "thermo"],
  steel: ["footprint", "plant", "recycle"],
  coal: ["coal"],
  controls: ["control"],
  making: ["casting", "forming", "welding"],
  forming: ["forming", "tensile"],
  plant: ["plant", "furnace", "finance"],
  safety: ["safety"],
  recycle: ["recycle", "footprint", "grade"],
  casting: ["casting"],
  weld: ["welding", "vickers"],
  failure: ["inspection", "fracture", "corrosion", "tensile"],
  fracture: ["fracture", "tensile"],
  sampling: ["sampling", "sieve"],
  surface: ["coating"],
};
const aliases = {
  math: "konversi satuan gradien turunan integral trapesium kalkulus regresi linear residu interpolasi",
  physics:
    "usaha gaya mekanika perpindahan gas ideal isoterm tekanan volume kalor sensibel kalorimetri",
  essay:
    "glosarium glossary istilah metalurgi referensi sitasi pustaka sumber grafik keterangan gambar sumbu",
  intern:
    "catatan lapangan observasi logbook ekskursi magang bukti berkas kerja praktik praktek",
  drawing: "skala sketsa dimensi diameter spesimen simbol diagram alir pembagi cabang pfd",
  water: "remediasi beban air terlarut konsentrasi pengenceran cu biometalurgi",
  pitting: "faktor sumuran pitting biometalurgi korosi lokal kupon",
  fractions: "fraksi terlarut distribusi unsur neraca logam massa biometalurgi",
  selectivity: "selektivitas pemisahan flotasi pengotor perolehan mineral gangue biometalurgi",
  biomaterial:
    "pembagian beban kekakuan aksial modulus pelat aus keausan pin cakram geser wear biomaterial",
  diversity: "keragaman keanekaragaman hayati shannon pielou pohon indeks ekologi kemerataan",
  marine: "pelat kapal maritim ultrasonik ut korosi laut peta ketebalan penipisan",
  alloy: "alloy baja cr screening seleksi paduan krom",
  rare: "rare earth pemisahan logam kritis tanah jarang nd neodimium",
  energy: "baterai battery siklus kapasitas retensi coulombic sel mah",
  engine: "carnot mesin kalor panas konversi energi efisiensi termal",
  powder: "powder sinter serbuk penyusutan densitas relatif porositas",
  high: "oksidasi temperatur tinggi pengelupasan kerak corrosion oxidation",
  electronic: "resistivitas konduktivitas listrik hambatan empat terminal probe",
  magnetic: "magnetisasi permeabilitas toroid magnetik kurva b-h",
  composite: "komposit serat fraksi volume voigt reuss modulus composite",
  ceramic: "archimedes porositas keramik refraktori serapan air",
  polymer: "rayapan mulur creep polimer modulus",
  topics: "kendali mutu kualitas xbar shewhart spc",
  compute: "interpolasi numerik galat lagrange",
  mineral: "liberasi mineral butir hitung titik",
  eco: "lingkungan energi emisi air limbah jejak per ton karbon",
  industry: "arus kas npv harga",
  money: "npv nilai kini arus kas investasi ekonomi sensitivitas harga",
  transport:
    "aliran pipa reynolds darcy blasius biot perpindahan panas konveksi konduksi pendinginan",
  thermo: "ellingham shomate nist energi bebas gibbs gas oksidasi termodinamika",
  pyro: "pembakaran tanur oksigen panas pirometalurgi",
  steel: "baja rute emisi",
  coal: "batubara batu bara kokas proksimat karbon tetap",
  controls: "kendali kontrol lonjakan respons waktu tunak overshoot",
  making: "manufaktur",
  forming: "rolling reduksi penampang deformasi pembentukan",
  plant: "neraca pabrik aliran antarunit biaya per ton flowsheet",
  safety: "k3 sop risiko bahaya keselamatan",
  recycle: "daur ulang skrap scrap recycling",
  casting: "coran pengecoran casting chvorinov pembekuan",
  weld: "welding pengelasan las busur sambungan",
  failure: "ndt inspeksi bukti foto kegagalan",
  fracture: "retak tegangan intensitas fracture",
  sampling: "pemercontohan sampling riffle pembagian sampel",
  surface: "ketebalan pelapis pelapisan coating permukaan",

  sieve:
    "sieve sizing pengayakan ayakan analisis ukuran grinding kominusi penggerusan bond f80 p80 screening",
  ops: "bond kominusi penggerusan grinding f80 p80",
  grade: "mass balance neraca massa recovery yield perolehan emas tembaga gold copper Au Cu",
  float: "flotation recovery flotasi kadar emas tembaga perolehan yield Au Cu",
  rust: "corrosion karat kupon weight loss",
  strength:
    "tensile uts tarik stress strain tegangan regangan modulus young offset luluh yield",
  hydro: "leaching pelindian ekstraksi elektrolisis faraday pengenceran electrolysis",
  phase: "tie line lever rule aturan tuas diagram fasa fase biner",
  heat: "heat treatment quenching tempering suhu kekerasan vickers",
  stats: "statistics statistik ulangan simpangan baku rerata interval",
  analytical: "calibration dilution kalibrasi pengenceran analitik",
  kinetic: "kinetics energi aktivasi arrhenius kinetika regresi laju reaksi",
  character: "vickers hardness kekerasan HV indentasi",
  power: "faraday elektroda elektrolisis muatan",
};
const moduleKeywords = {
  thermal: "biot panas konduksi konveksi",
  finance: "npv investasi",
  welding: "las pengelasan",
  vickers: "vickers hv indentasi",
  arrhenius: "arrhenius aktivasi",
  electro: "faraday elektrolisis electrolysis",
  calibration: "kalibrasi pengenceran",
  wear: "aus keausan wear geser pin cakram",
  calculus: "gradien turunan integral trapesium kalkulus",
  regression: "regresi linear residu",
  compute: "interpolasi",
  gas: "gas ideal isoterm tekanan volume",
  calorimetry: "kalor sensibel kalorimetri",
  references: "referensi sitasi pustaka sumber metodologi",
  figures: "grafik keterangan gambar sumbu",
  symbols: "simbol diagram alir pembagi cabang pfd",
};
function findCourses(catalog, query = "", campus = "", term = "") {
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  return catalog.rows
    .flatMap(([school, semester, code, name, topic], index) => {
      if (
        (campus && school !== campus) ||
        (term && (term === "Pilihan" ? /^[1-8]$/.test(semester) : term !== semester))
      )
        return [];
      const [phase, title] = catalog.topics[topic];
      const direct = (name + " " + code).toLowerCase(),
        tags = (direct + " " + title + " " + (aliases[topic] || "")).toLowerCase();
      const match = (word) =>
        // Avoid matching "agama" inside "keragaman" in the ecology exercise.
        word.length <= 2 || word === "agama"
          ? tags.split(/[^a-z0-9]+/).includes(word)
          : tags.includes(word);
      if (!words.every(match)) return [];
      const active = activities[topic] || [];
      const priority = active.find((k) =>
        words.some((w) => moduleKeywords[k]?.split(" ").includes(w)),
      );
      const tools =
        priority && active.includes(priority)
          ? [priority, ...active.filter((k) => k !== priority)]
          : words.some((w) => ["cu", "tembaga", "copper"].includes(w)) &&
              active.includes("grade")
            ? ["grade", ...active.filter((k) => k !== "grade")]
            : active;
      const score =
        (words.every((w) => direct.includes(w)) ? 4 : 0) +
        (/^R\d+$/.test(phase) ? 2 : 0) +
        (active.length ? 1 : 0);
      return [{ school, semester, code, name, topic, index, tools, score }];
    })
    .sort((a, b) => b.score - a.score);
}

// A module can be more specific than the course that includes it.
const moduleTerms = {
  sieve: aliases.sieve,
  gold: "flotasi flotation gold recovery perolehan yield",
  grade: "flotasi flotation copper recovery perolehan yield",
  fieldbook: aliases.intern,
  xbar: aliases.topics,
};
function findModules(catalog, instruments, query = "", members = Object.keys(instruments)) {
  const words = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const keys = members.filter((k) => Object.hasOwn(instruments, k));
  if (!words.length) return keys;
  const matches = new Set();
  for (const [k, m] of Object.entries(instruments)) {
    const text = [m.name, m.title, m.short, m.course, m.desc, ...m.cols, moduleKeywords[k], moduleTerms[k]]
      .join(" ")
      .toLowerCase();
    const match = (word) =>
      word.length <= 2 || word === "agama"
        ? text.split(/[^\p{L}\p{N}\p{M}]+/u).includes(word)
        : text.includes(word);
    if (words.every(match)) matches.add(k);
  }
  // Resolve course codes and aliases before applying the subject filter.
  if (!matches.size) {
    for (const course of findCourses(catalog, query))
      for (const key of course.tools) matches.add(key);
  }
  return keys.filter((k) => matches.has(k));
}
export { findCourses, findModules };
