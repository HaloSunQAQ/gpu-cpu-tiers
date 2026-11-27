// Emit a compact JS literal for the Univer program that writes one sheet per vendor.
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(process.argv[2] || ".");
const spec = JSON.parse(fs.readFileSync(path.join(ROOT, "data", "soc_vendor_spec.json"), "utf8"));
const BUCKETS = spec.buckets;
const ORDER = ["高通", "联发科", "苹果", "华为", "三星", "紫光展锐", "谷歌", "小米"];
const NAME = { Apple: "苹果", 小米: "小米" };
const EN = {
  高通: "Qualcomm",
  联发科: "MediaTek",
  苹果: "Apple",
  华为: "HiSilicon",
  三星: "Samsung",
  紫光展锐: "UNISOC",
  谷歌: "Google",
  小米: "Xiaomi",
};

const out = [];
for (const raw of ORDER) {
  const key = raw === "苹果" ? "Apple" : raw;
  const rows = spec.vendors[key];
  if (!rows) continue;
  const lines = [];
  for (const r of rows) {
    const cells = BUCKETS.map((b) => r.cells[b].map((c) => `${c.name}~${c.r23}`).join(";"));
    lines.push(`[${r.year},${r.count},"${cells[0]}","${cells[1]}","${cells[2]}","${cells[3]}"]`);
  }
  out.push(`"${raw}":{en:"${EN[raw]}",rows:[${lines.join(",")}]}`);
}
const js = `{${out.join(",\n")}}`;
const p = path.join(ROOT, "data", "soc_vendor_literal.txt");
fs.writeFileSync(p, js, "utf8");
console.log(`wrote ${p} (${js.length} chars)`);
