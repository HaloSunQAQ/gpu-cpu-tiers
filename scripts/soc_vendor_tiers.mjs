// Re-tier phone SoCs by *product line* (vendor's own positioning), not by
// benchmark score. 定位由厂商产品线决定：华为麒麟 9 系年年是旗舰（哪怕被制裁
// 只有 5486 分），而跑分高不代表旗舰（9070 XT 对 5090 是错位竞争，不是旗舰）。
import fs from "node:fs";
import path from "node:path";

const ROOT = process.argv[2] || ".";
const csv = fs.readFileSync(path.join(ROOT, "data", "soc.csv"), "utf8").replace(/^\uFEFF/, "");

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else quoted = false; }
      else field += ch;
      continue;
    }
    if (ch === '"') quoted = true;
    else if (ch === ",") { row.push(field); field = ""; }
    else if (ch === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (ch !== "\r") field += ch;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  const head = rows.shift().map((h) => h.trim());
  return rows.filter((r) => r.some((c) => c.trim())).map((r) => Object.fromEntries(head.map((h, i) => [h, (r[i] || "").trim()])));
}

const shortName = (name) =>
  String(name)
    .replace(/^Qualcomm\s+/i, "").replace(/^MediaTek\s+/i, "").replace(/^Apple\s+/i, "")
    .replace(/^Snapdragon\s+/i, "骁龙 ").replace(/^Dimensity\s+/i, "天玑 ")
    .replace(/^Kirin\s+/i, "麒麟 ").replace(/^Exynos\s+/i, "Exynos ")
    .replace(/^Tensor\s+/i, "Tensor ").replace(/^Helio\s+/i, "曦力 ")
    .replace(/\s+/g, " ").trim();

const VENDORS = {
  高通: {
    en: "Qualcomm",
    cols: ["骁龙 8 系（旗舰）", "8s / 7+ 系（次旗舰）", "骁龙 7 系（中端）", "6 系 / 4 系（入门）"],
    tier: (n) => (/^骁龙 8s|^骁龙 7\+/.test(n) ? 1 : /^骁龙 8/.test(n) ? 0 : /^骁龙 7/.test(n) ? 2 : /^骁龙 [89]\d\d/.test(n) ? 0 : /^骁龙 7\d\d/.test(n) ? 2 : 3),
  },
  联发科: {
    en: "MediaTek",
    cols: ["天玑 9 系（旗舰）", "天玑 8 系（次旗舰）", "天玑 7 系（中端）", "6 系 / 曦力（入门）"],
    tier: (n) => (/^天玑 9/.test(n) ? 0 : /^天玑 8/.test(n) ? 1 : /^天玑 7/.test(n) ? 2 : 3),
  },
  苹果: {
    en: "Apple",
    cols: ["A 系（iPhone 旗舰）", "M 系（Mac）", "其他", ""],
    tier: (n) => (/^M\d/.test(n) ? 1 : /^A\d/.test(n) ? 0 : 2),
  },
  华为: {
    en: "HiSilicon",
    cols: ["麒麟 9 系（旗舰）", "麒麟 8 系（中高端）", "麒麟 7 系（入门）", "其他"],
    tier: (n) => (/^麒麟 9/.test(n) ? 0 : /^麒麟 8/.test(n) ? 1 : /^麒麟 7/.test(n) ? 2 : 3),
  },
  三星: {
    en: "Samsung",
    cols: ["Exynos 2 系（当代旗舰）", "Exynos 1 系（中端）", "Exynos 9 系（旧旗舰）", "7 / 8 系（入门）"],
    tier: (n) => (/^Exynos 2/.test(n) ? 0 : /^Exynos 1/.test(n) ? 1 : /^Exynos 9/.test(n) ? 2 : 3),
  },
  紫光展锐: {
    en: "UNISOC",
    cols: ["T9 / T8 系", "T7 系", "T6 系", "SC 系 / 其他"],
    tier: (n) => (/^展锐 T[98]/.test(n) ? 0 : /^展锐 T7/.test(n) ? 1 : /^展锐 T6/.test(n) ? 2 : 3),
  },
  谷歌: {
    en: "Google",
    cols: ["Tensor 系（旗舰）", "", "", ""],
    tier: () => 0,
  },
  小米: {
    en: "Xiaomi",
    cols: ["玄戒 O 系（旗舰）", "", "", ""],
    tier: () => 0,
  },
};

const num = (v) => { const n = Number(String(v).replace(/[^0-9.]/g, "")); return Number.isFinite(n) && n > 0 ? n : null; };
const ALIAS = { Apple: "苹果", Qualcomm: "高通", MediaTek: "联发科", HiSilicon: "华为", Samsung: "三星", Google: "谷歌", UNISOC: "紫光展锐" };
const K = 0.95;
const chips = [];
for (const r of parseCsv(csv)) {
  const gb6 = num(r.gb6_multi);
  if (!gb6) continue;
  const raw = (r.vendor || "").trim();
  const vendor = /玄戒|Xring/i.test(r.name || "") ? "小米" : ALIAS[raw] || raw;
  if (!VENDORS[vendor]) continue;
  chips.push({ name: shortName(r.name), vendor, year: Number(r.year) || 0, r23: Math.round(gb6 * K) });
}

// same silicon under different names -> keep best once
const normKey = (n) => n.toLowerCase().replace(/\b(series|for galaxy|版)\b/g, "").replace(/\s+/g, "").replace(/gen\s*(\d)/g, "gen$1").replace(/[（）()]/g, "").replace(/v$/, "");
const best = new Map();
for (const c of chips) { const k = normKey(c.name); const p = best.get(k); if (!p || c.r23 > p.r23) best.set(k, c); }
const uniq = [...best.values()];
for (const c of uniq) c.tier = VENDORS[c.vendor].tier(c.name);

const years = [...new Set(uniq.map((c) => c.year))].sort((a, b) => b - a);
const out = {};
for (const [vendor, meta] of Object.entries(VENDORS)) {
  const rows = [];
  for (const y of years) {
    const mine = uniq.filter((c) => c.vendor === vendor && c.year === y);
    if (!mine.length) continue;
    const cells = meta.cols.map((_, i) =>
      mine.filter((c) => c.tier === i).sort((a, b) => b.r23 - a.r23).slice(0, 4).map((c) => `${c.name}~${c.r23}`).join(";"),
    );
    rows.push([y, mine.length, ...cells]);
  }
  out[vendor] = { en: meta.en, cols: meta.cols, rows };
}

const lit = "{" + Object.entries(out).map(([v, o]) =>
  `${JSON.stringify(v)}:{en:${JSON.stringify(o.en)},cols:${JSON.stringify(o.cols)},rows:${JSON.stringify(o.rows)}}`,
).join(",\n") + "}";
fs.writeFileSync(path.join(ROOT, "data", "soc_vendor_tier_literal.txt"), lit, "utf8");
const total = Object.values(out).reduce((n, o) => n + o.rows.reduce((m, r) => m + r[1], 0), 0);
console.log("chips", uniq.length, "in tables", total, "chars", lit.length);
for (const [v, o] of Object.entries(out)) {
  const per = o.cols.map((c, i) => `${c || "—"}:${o.rows.reduce((n, r) => n + (r[2 + i] ? r[2 + i].split(";").length : 0), 0)}`);
  console.log(` ${v.padEnd(5)} rows ${String(o.rows.length).padStart(2)} | ${per.join(" ")}`);
}
