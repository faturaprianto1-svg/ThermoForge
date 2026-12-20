// A match indicates an available exercise, never completion of a whole course.
const activities = {
  sieve: ["sieve", "gold", "grade"],
  ops: ["sieve"],
  intro: ["gold", "sieve", "grade", "corrosion", "tensile"],
  grade: ["gold", "grade"],
  float: ["gold", "grade"],
  rust: ["corrosion"],
  strength: ["tensile"],
  character: ["tensile"],
  failure: ["corrosion", "tensile"],
  mineral: ["sieve"],
  forming: ["tensile"],
  fracture: ["tensile"],
  recycle: ["grade"],
  sampling: ["sieve"],
};
const aliases = {
  sieve:
    "sieve sizing pengayakan ayakan analisis ukuran grinding kominusi penggerusan bond f80 p80 screening",
  ops: "bond kominusi penggerusan grinding f80 p80",
  grade: "mass balance neraca massa recovery yield perolehan emas tembaga gold copper Au Cu",
  float: "flotation recovery flotasi kadar emas tembaga perolehan yield Au Cu",
  rust: "corrosion karat kupon weight loss",
  strength: "tensile uts tarik stress strain tegangan regangan",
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
        word.length <= 2 ? tags.split(/[^a-z0-9]+/).includes(word) : tags.includes(word);
      if (!words.every(match)) return [];
      const active = activities[topic] || [];
      const tools =
        words.some((w) => ["cu", "tembaga", "copper"].includes(w)) && active.includes("grade")
          ? ["grade", ...active.filter((k) => k !== "grade")]
          : active;
      const score =
        (words.every((w) => direct.includes(w)) ? 4 : 0) +
        (phase === "R1" ? 2 : 0) +
        (active.length ? 1 : 0);
      return [{ school, semester, code, name, topic, index, tools, score }];
    })
    .sort((a, b) => b.score - a.score);
}
export { findCourses };
