// Prepare per-vendor phone SoC matrices for the Excel rebuild.
// Reads data/soc.csv and prints a compact JSON spec per vendor.
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(process.argv[2] || ".");
const csv = fs.readFileSync(path.join(ROOT, "data", "soc.csv"), "utf8").replace(/^\uFEFF/, "");

function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = "";
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"') {
        if (text[i + 1] === '"') {
          field += '"';
          i++;
        } else quoted = false;
      } else field += ch;
      continue;
    }
    if (ch === '"') quoted = true;
    else if (ch === ",") {
      row.push(field);
      field = "";
    } else if (ch === "\n") {
      row.push(field);
      rows.push(row);
      row = [];
      field = "";
    } else if (ch !== "\r") field += ch;
  }
  if (field.length || row.length) {
    row.push(field);
    rows.push(row);
  }
  const head = rows.shift().map((h) => h.trim());
  return rows.filter((r) => r.some((c) => c.trim())).map((r) => Object.fromEntries(head.map((h, i) => [h, (r[i] || "").trim()])));
}

const rows = parseCsv(csv);
const num = (v) => {
  const n = Number(String(v).replace(/[^0-9.]/g, ""));
  return Number.isFinite(n) && n > 0 ? n : null;
};

// Short display name: drop vendor prefix, keep generational tail.
const VENDOR_LABEL = {
  "Apple": "Apple",
  "高通": "高通",
  "联发科": "联发科",
  "华为": "华为",
  "三星": "三星",
  "谷歌": "谷歌",
  "小米": "小米",
  "紫光展锐": "紫光展锐",
};

function shortName(name) {
  let n = name.trim();
  n = n.replace(/^Qualcomm\s+/i, "").replace(/^MediaTek\s+/i, "").replace(/^Apple\s+/i, "");
  n = n.replace(/^Snapdragon\s+/i, "骁龙 ").replace(/^Dimensity\s+/i, "天玑 ");
  n = n.replace(/^Kirin\s+/i, "麒麟 ").replace(/^Exynos\s+/i, "Exynos ");
  n = n.replace(/^Tensor\s+/i, "Tensor ").replace(/^Helio\s+/i, "曦力 ");
  return n.replace(/\s+/g, " ").trim();
}

const K = 0.95; // GB6 multi -> Cinebench R23 multi equivalent
const chips = [];
for (const r of rows) {
  const gb6 = num(r.gb6_multi);
  if (!gb6) continue;
  const raw = (r.vendor || "").trim();
  // csv keeps a generic "其他" bucket; 玄戒 (Xring) is Xiaomi's own silicon.
  const vendor = /玄戒|Xring/i.test(r.name || "") ? "小米" : raw || "其他";
  chips.push({
    name: shortName(r.name || ""),
    vendor,
    year: Number(r.year) || 0,
    gb6,
    r23: Math.round(gb6 * K),
  });
}
chips.sort((a, b) => b.r23 - a.r23);

// Same silicon often appears twice under source-specific names
// ("骁龙 8 Elite Gen 5 V Series" vs "骁龙 8 Elite Gen5"), sometimes in
// different years because the phone shipped later. Keep the best score once.
const normKey = (n) =>
  n
    .toLowerCase()
    .replace(/\b(series|for galaxy|版)\b/g, "")
    .replace(/\s+/g, "")
    .replace(/gen\s*(\d)/g, "gen$1")
    .replace(/[（）()]/g, "")
    .replace(/v$/, "");
const best = new Map();
for (const c of chips) {
  const k = normKey(c.name);
  const prev = best.get(k);
  if (!prev || c.r23 > prev.r23) best.set(k, c);
}
const deduped = [...best.values()];
console.log(`chips ${chips.length} -> ${deduped.length} after same-silicon merge`);

// Buckets are relative to the best chip of that same year, so "旗舰" means
// "the fastest thing released that year", not a fixed score.
const byYear = new Map();
for (const c of deduped) {
  if (!byYear.has(c.year)) byYear.set(c.year, []);
  byYear.get(c.year).push(c);
}
const bucketOf = new Map();
for (const [, list] of byYear) {
  const top = list[0].r23;
  for (const c of list) {
    const ratio = c.r23 / top;
    c.bucket = ratio >= 0.8 ? "旗舰" : ratio >= 0.55 ? "次旗舰" : ratio >= 0.33 ? "中端" : "入门";
    bucketOf.set(c, c.bucket);
  }
}

const years = [...byYear.keys()].sort((a, b) => b - a);
const vendors = [...new Set(chips.map((c) => c.vendor))];
const BUCKETS = ["旗舰", "次旗舰", "中端", "入门"];

const out = { years, buckets: BUCKETS, vendors: {} };
for (const v of vendors) {
  const rowsOut = [];
  for (const y of years) {
    const cells = {};
    for (const b of BUCKETS) {
      const picks = chips
        .filter((c) => c.vendor === v && c.year === y && c.bucket === b)
        .sort((a, b2) => b2.r23 - a.r23)
        .slice(0, 4);
      cells[b] = picks.map((c) => ({ name: c.name, r23: c.r23 }));
    }
    const count = BUCKETS.reduce((n, b) => n + cells[b].length, 0);
    if (count) rowsOut.push({ year: y, count, cells });
  }
  out.vendors[v] = rowsOut;
}

const specPath = path.join(ROOT, "data", "soc_vendor_spec.json");
fs.writeFileSync(specPath, JSON.stringify(out, null, 1), "utf8");
const total = Object.values(out.vendors).reduce((n, rs) => n + rs.reduce((m, r) => m + r.count, 0), 0);
console.log(`wrote ${specPath}`);
console.log(`years ${years[0]}..${years[years.length - 1]} · vendors ${Object.keys(out.vendors).length} · chips ${total}`);
for (const [v, rs] of Object.entries(out.vendors)) {
  console.log(`  ${v.padEnd(6)} rows ${String(rs.length).padStart(2)} · chips ${rs.reduce((n, r) => n + r.count, 0)}`);
}
