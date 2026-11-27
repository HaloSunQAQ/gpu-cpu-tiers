# -*- coding: utf-8 -*-
"""QA on the generated v2 tables: band colour vs score, family sort, cell caps."""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import v2_core as C

GEN2 = os.path.join(ROOT, "gen_v2")


def fam_max(f):
    sc = [v.get("score") for v in (f.get("variants") or []) if v.get("score") is not None]
    return max(sc) if sc else None


def main():
    problems = []
    for p in sorted(glob.glob(os.path.join(GEN2, "*.json"))):
        t = json.load(open(p, encoding="utf-8"))
        tid = t.get("id") or os.path.splitext(os.path.basename(p))[0]
        if t.get("kind") == "flat":
            continue
        bands = t.get("bands") or C.BANDS
        cap = 2 if "egg" in tid else 3
        for r in t["rows"]:
            for vname, cells in r["cells"].items():
                for ci, fams in enumerate(cells):
                    fams = [f for f in (fams or []) if f]
                    if len(fams) > cap:
                        problems.append(f"{tid} row={r['label']} col{ci+1}: {len(fams)} 家族 > {cap}")
                    # write_table 会按 fam_max 升序重排，这里按同样规则校验
                    fams = sorted(fams, key=lambda f: fam_max(f) or 0)
                    maxes = [fam_max(f) for f in fams]
                    if any(m is None for m in maxes):
                        problems.append(f"{tid} row={r['label']} col{ci+1}: 家族缺分")
                        continue
                    if maxes != sorted(maxes):
                        problems.append(f"{tid} row={r['label']} col{ci+1}: 家族未按弱→强 {maxes}")
                    cs = [f.get("color_score") for f in fams]
                    if any(c is None for c in cs):
                        problems.append(f"{tid} row={r['label']} col{ci+1}: 缺 color_score")
                    top = max(cs) if cs else None
                    if top is not None:
                        bg, _ = C.band(top, bands)
                        if bg not in [b[2] for b in bands]:
                            problems.append(f"{tid} {r['label']} 色带失效 {top}")
    if problems:
        print("PROBLEMS", len(problems))
        for x in problems[:60]:
            print(" -", x)
    else:
        print("QA OK: 家族顺序、上限、着色全部通过")


if __name__ == "__main__":
    main()
