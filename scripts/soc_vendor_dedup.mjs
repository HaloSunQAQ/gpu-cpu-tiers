// Collapse same-chip entries that differ only by source-specific naming
// (e.g. "骁龙 8 Elite Gen 5 Series" vs "骁龙 8 Elite Gen5"), keeping the higher score.
import fs from "node:fs";
import path from "node:path";

const DATA = path.join(import.meta.dirname, "..", "data");
const SRC = path.join(DATA, "soc_vendor_spec.json");
const OUT = path.join(DATA, "soc_vendor_spec_dedup.json");

const norm = (n) =>
  String(n)
    .toLowerCase()
    .replace(/\b(series|series\s*版)\b/g, "")
    .replace(/\s+/g, "")
    .replace(/gen\s*(\d)/g, "gen$1")
    .replace(/[（）()]/g, "");

const spec = JSON.parse(fs.readFileSync(SRC, "utf8"));
const seen = new Map(); // normName -> {name, r23, year, vendor}
const report = [];

for (const vendor of Object.keys(spec.vendors)) {
  for (const y of spec.vendors[vendor]) {
    for (const tier of Object.keys(y.cells)) {
      const keep = [];
      for (const c of y.cells[tier]) {
        const k = norm(c.name);
        const prev = seen.get(k);
        if (prev && (prev.r23 >= c.r23 || Math.abs(prev.year - y.year) <= 1)) {
          report.push(`${vendor} ${y.year}/${tier} 「${c.name}」~${c.r23} 丢弃（与 ${prev.year}「${prev.name}」~${prev.r23} 同芯）`);
          if (c.r23 > prev.r23 && prev.year === y.year) {
            // same year: keep the higher one inside that cell
            const i = keep.indexOf(prev);
            if (i >= 0) keep[i] = c;
            prev.r23 = c.r23;
            prev.name = c.name;
          }
          continue;
        }
        seen.set(k, { name: c.name, r23: c.r23, year: y.year, vendor });
        keep.push(c);
      }
      y.cells[tier] = keep.sort((a, b) => b.r23 - a.r23);
    }
    const all = Object.values(y.cells).flat();
    y.count = all.length;
  }
}

fs.writeFileSync(OUT, JSON.stringify(spec), "utf8");
const total = Object.values(spec.vendors).reduce((n, arr) => n + arr.reduce((m, y) => m + y.count, 0), 0);
console.log("dropped:", report.length, "total:", total);
for (const line of report) console.log("  " + line);
