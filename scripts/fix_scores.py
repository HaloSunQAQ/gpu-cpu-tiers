# -*- coding: utf-8 -*-
"""Score corrections applied after split_base/fix_platform, before rendering.

Source-site values are kept everywhere except where the site is demonstrably wrong:

* R9 9950X3D2 — TopCPU's 38579 is an air-cooled engineering-sample run (HWBot leak,
  2026-04-15, 95–96 °C thermal wall, clock pinned at ~5.19 GHz). Retail reviews
  (StorageReview 2026-04-20: CB R23 multi 42,555 = +6% over 9950X3D's 39,993;
  エルミタージュ秋葉原 2026-04-22: +4–5%) put it clearly above 9950X3D. Scaled onto
  this table's own 9950X3D = 42,369 => ≈44,500–45,100, stored as 44,500 (est, "~").
"""
import io, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN2 = os.path.join(ROOT, "gen_v2")

FIXES = {"AMD Ryzen 9 9950X3D2": 44500}


def main():
    p = os.path.join(GEN2, "cpu_desktop_amd.json")
    tbl = json.load(io.open(p, encoding="utf-8"))
    hit = []
    for r in tbl["rows"]:
        for cols in r["cells"].values():          # cols = [ [fam, ...], ... ] per tier
            for fams in cols:
                for fam in fams:
                    for v in fam.get("variants", []):
                        if v.get("name") in FIXES:
                            v["score"] = FIXES[v["name"]]
                            v["est"] = True
                            hit.append((r["label"], v["name"], v["score"]))
                    sc = [v.get("score") for v in fam.get("variants", []) if v.get("score") is not None]
                    if sc:
                        fam["color_score"] = max(sc)
    note = ("R9 9950X3D2 标 ~：源站 38579 是风冷工程样片成绩（HWBot 2026-04-15，撞 95–96 °C 温度墙），"
            "零售实测（StorageReview CB R23 42,555，比 9950X3D 高约 6%）按本表标度折算约 44,500–45,100，取 44,500。")
    tbl["footnote"] = (tbl.get("footnote", "").rstrip("。") + "。" + note).replace("。。", "。")
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(tbl, f, ensure_ascii=False, indent=1)
    print("fixed", hit)


if __name__ == "__main__":
    main()
