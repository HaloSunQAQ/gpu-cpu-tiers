# -*- coding: utf-8 -*-
"""Move the mislabelled Panther Lake mobile SKUs out of the desktop Intel table.

TopCPU files Core Ultra 5 322 / 325 / 332 / 335 under the desktop chart, but Panther
Lake has no desktop part — they are mobile chips. v1 swallowed them, which put a
8.7k mobile score in the desktop 5-series column next to 25k+ Arrow Lake Refresh.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN2 = os.path.join(ROOT, "gen_v2")

MOBILE = re.compile(r"Ultra 5 (322|325|332|335)\b")


def is_mobile(fam):
    names = [v.get("name", "") for v in fam.get("variants", [])]
    return bool(names) and all(MOBILE.search(n) for n in names)


def load(tid):
    return json.load(io.open(os.path.join(GEN2, tid + ".json"), encoding="utf-8"))


def save(tid, tbl):
    with io.open(os.path.join(GEN2, tid + ".json"), "w", encoding="utf-8") as f:
        json.dump(tbl, f, ensure_ascii=False, indent=1)


def main():
    moved = []
    desk = load("cpu_desktop_intel")
    for r in desk["rows"]:
        for vendor, cols in r["cells"].items():
            for i, fams in enumerate(cols):
                keep = [f for f in fams if not is_mobile(f)]
                for f in fams:
                    if is_mobile(f):
                        moved.append(f)
                cols[i] = keep
        if "Panther Lake" in r["label"]:
            r["label"] = r["label"].split("/")[0].strip()
            r["sub"] = "Intel 刷新（Arrow Lake Refresh）"
    extra = "桌面表已剔除源站误标为桌面的 Panther Lake 移动 SKU（Core Ultra 5 322 / 325 / 332 / 335），它们并入「移动CPU·Intel」。"
    desk["footnote"] = (desk.get("footnote", "").rstrip("。") + "。" + extra).replace("。。", "。")
    save("cpu_desktop_intel", desk)

    if moved:
        lap = load("cpu_laptop_intel")
        target = None
        for r in lap["rows"]:
            if r["label"].startswith("2025–2026"):
                target = r
        if target:
            cols = target["cells"]["Intel"]
            col = cols[2] if len(cols) > 2 else cols[-1]          # 5 系
            names_in = {v["name"] for f in col for v in f["variants"]}
            for f in moved:
                if f["variants"][0]["name"] in names_in:
                    continue
                col.append(f)
            col.sort(key=lambda f: -(f.get("color_score") or 0))
            target["cells"]["Intel"][2] = col[:3]
            save("cpu_laptop_intel", lap)
    print("moved", [f["variants"][0]["name"] for f in moved])


if __name__ == "__main__":
    main()
