# -*- coding: utf-8 -*-
"""Build SoC (phone/tablet) and console/handheld tables from data\\*.csv."""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import v2_core as C

DATA = os.path.join(ROOT, "data")
GEN2 = os.path.join(ROOT, "gen_v2")


def read_csv(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8-sig") as f:
        return [dict(r) for r in csv.DictReader(f)]


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace("~", "").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def pick(row, *keys):
    for k in keys:
        if k in row and str(row[k]).strip() not in ("", "None"):
            return str(row[k]).strip()
    return ""


def dump(tid, tbl):
    with open(os.path.join(GEN2, tid + ".json"), "w", encoding="utf-8") as f:
        json.dump(tbl, f, ensure_ascii=False, indent=1)
    print("wrote", tid)


def vendor_norm(v):
    v = (v or "").strip()
    low = v.lower()
    if "apple" in low or "苹果" in v:
        return "苹果"
    if "qualcomm" in low or "snapdragon" in low or "高通" in v or "骁龙" in v:
        return "高通"
    if "mediatek" in low or "dimensity" in low or "helio" in low or "联发科" in v or "天玑" in v or "曦力" in v:
        return "联发科"
    if "hisilicon" in low or "kirin" in low or "华为" in v or "麒麟" in v:
        return "华为"
    if "samsung" in low or "exynos" in low or "三星" in v:
        return "三星"
    if "google" in low or "tensor" in low or "谷歌" in v:
        return "谷歌"
    if "xiaomi" in low or "xring" in low or "玄戒" in v or "小米" in v:
        return "小米"
    if "unisoc" in low or "紫光" in v or "展锐" in v:
        return "紫光展锐"
    return "其他"


def vendor_from_name(name, vendor):
    """Fall back to the model name when the vendor column is blank/unknown."""
    got = vendor_norm(vendor)
    if got != "其他":
        return got
    return vendor_norm(name)


def clean_name(s):
    """Cosmetic: merged families must not read 'X Plus+' or 'X++'."""
    s = (s or "").replace("Plus+", "Plus").replace("++", "+")
    return s.strip()


def clean_note(s):
    """Compact the long provenance notes into something readable in one column."""
    import re
    s = s or ""
    src = "极客湾实测" if "极客湾" in s else ("NanoReview 汇总" if "NanoReview" in s else "")
    m = re.search(r"综合分\s*([0-9.]+)", s)
    if src and m:
        return "%s · 综合分 %s" % (src, m.group(1))
    if src:
        return src
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[；;、:：,，]+$", "", re.sub(r"\s+", " ", s).strip())
    return s[:46] + ("…" if len(s) > 46 else "")


COLS = ["旗舰", "次旗舰", "中端", "入门"]

# 手机 GB6 多核 → 同代 x86 R23 多核的量级换算（统一色标用，不是精确换算）。
# 标定样本是同时有 GB6 与 R23 实测的 Apple 芯片：M4 10 核 14987→13833 (0.92)、
# M4 9 核 13295→13350 (1.00)、M1 8035→7782 (0.97)、M1 Max 12480→12440 (1.00)，取 0.95。
SOC_TO_R23 = 0.95


def build_soc():
    rows = read_csv("soc.csv")
    if not rows:
        print("no soc.csv")
        return
    items = []
    for r in rows:
        multi = num(pick(r, "gb6_multi", "gb6_mt", "multi"))
        if multi is None:
            continue
        name = pick(r, "name", "soc", "型号")
        items.append({
            "name": name,
            "short": C.short_name(name),
            "vendor": vendor_from_name(name, pick(r, "vendor", "厂商")),
            "year": pick(r, "year", "年份"),
            "single": num(pick(r, "gb6_single", "gb6_st", "single")),
            "multi": multi,
            "r23": multi * SOC_TO_R23,
            "gpu_metric": pick(r, "gpu_metric", "gpu_metric_name"),
            "gpu": num(pick(r, "gpu_score", "gpu")),
            "note": pick(r, "notes", "note", "备注"),
            "src": pick(r, "source_url", "source"),
        })
    items.sort(key=lambda x: -x["multi"])
    print("soc items", len(items), "max R23 等效", int(items[0]["r23"]))

    years = sorted({i["year"] for i in items if i["year"]})
    trows = []
    for y in years:
        group = [i for i in items if i["year"] == y]
        if not group:
            continue
        # 行标签 = 该代（该年）各家代表芯片，让「一代」看得见名字，而不是只有一个年份
        head, seen = [], set()
        for g in sorted(group, key=lambda x: -x["multi"]):
            if g["vendor"] in seen:
                continue
            seen.add(g["vendor"])
            head.append(g["short"])
            if len(head) == 3:
                break
        label = " · ".join(head)
        if len(label) > 34 and len(head) == 3:
            label = " · ".join(head[:2])
        top = max(g["multi"] for g in group)
        buckets = {c: [] for c in COLS}
        for g in group:
            rel = g["multi"] / top if top else 0
            if rel >= 0.80:
                buckets["旗舰"].append(g)
            elif rel >= 0.55:
                buckets["次旗舰"].append(g)
            elif rel >= 0.33:
                buckets["中端"].append(g)
            else:
                buckets["入门"].append(g)
        cells = []
        for c in COLS:
            bykey, order = {}, []
            for g in sorted(buckets[c], key=lambda x: -x["multi"]):
                base = g["short"].split(" (")[0]
                key = (base, g["multi"])
                if key not in bykey:
                    bykey[key] = []
                    order.append(key)
                bykey[key].append(g)
            fams = []
            for key in order[:3]:
                gs = bykey[key]
                base = key[0]
                if len(gs) > 1:
                    inner = [g["short"].split(" (")[1].rstrip(")") for g in gs if " (" in g["short"]]
                    nm = base + (" (" + "/".join(inner) + ")" if inner else "")
                else:
                    nm = gs[0]["short"]
                fams.append({"family": nm, "color_score": gs[0]["r23"],
                             "variants": [{"name": nm, "suffix": "",
                                           "score": gs[0]["r23"], "est": True}]})
            cells.append(fams)
        trows.append({"label": label, "sub": "%s · %d 颗" % (y, len(group)), "cells": {"SoC": cells}})

    tl = {
        "id": "soc", "sheet_name": "手机SoC·旗舰到入门",
        "title": "手机 SoC · 芯片代 × 档位",
        "subtitle": "折算 R23 多核 · 同 PC 色标 · 2014–2026",
        "axis_label": "芯片代", "brand": "高通",
        "vendors": [{"name": "SoC", "title": "手机 / 平板 SoC（同代跨厂商并排）", "cols": COLS}],
        "rows": trows,
        "footnote": "分数：Geekbench 6 多核实测值 × 0.95 折算成「R23 多核等效」（M4 14987→13833、M1 8035→7782 等双基准样本标定），"
                    "目的是让手机与桌面 CPU 落在同一张绝对色标上——所以本表最高档只到 8000–16000（黄），"
                    "红色档（≥32000）留给 9950X3D 那一档桌面 CPU，手机再快也进不去。原始 GB6 分见「手机SoC·全量」。"
                    "行 = 芯片代（每行一组同代旗舰，行首标出该代代表芯片；苹果 A 系 9 月、骁龙/天玑 Q4 发布，跨厂商按上市年对齐），"
                    "列 = 该代内相对档位（以当年最高分为基准：≥80% 旗舰、55–80% 次旗舰、33–55% 中端、<33% 入门）。"
                    "2014–2015 年 GB6 收录极少（1–3 颗），这两代的档位没有参考价值，只作起点。"
                    "GPU 侧极客湾用 3DMark Steel Nomad Light / Wild Life Extreme，与桌面 Time Spy 不可换算，不并进 GPU 表。",
    }
    dump("soc", tl)

    tflat = {
        "id": "soc_all", "kind": "flat", "sheet_name": "手机SoC·全量",
        "title": "手机 SoC · 全量逐颗清单",
        "subtitle": "GB6 多核降序 · 含中低端",
        "brand": "高通",
        "cols": [
            {"key": "name", "label": "SoC", "width": 30},
            {"key": "vendor", "label": "厂商", "width": 11},
            {"key": "year", "label": "年份", "center": True, "width": 8},
            {"key": "single", "label": "GB6 单核", "center": True, "width": 11},
            {"key": "multi", "label": "GB6 多核", "center": True, "width": 11},
            {"key": "r23", "label": "R23 多核等价", "band": True, "center": True, "width": 13},
            {"key": "gpu", "label": "GPU（极客湾口径）", "center": True, "width": 20},
            {"key": "note", "label": "备注", "width": 38},
        ],
        "rows": [{"name": i["name"], "vendor": i["vendor"], "year": i["year"],
                  "single": (int(i["single"]) if i["single"] else "—"),
                  "multi": int(i["multi"]),
                  "r23": "≈%d" % int(round(i["r23"])),
                  "gpu": (i["gpu_metric"] + " " + str(int(i["gpu"])) if i["gpu"] else "—"),
                  "note": clean_note(i["note"])} for i in items],
        "footnote": "GB6 = Geekbench 6；R23 多核等价 = GB6 多核 × 0.95（按 Apple M 系同时有双基准的样本标定，只用于统一色标，"
                    "误差 ±10%，别当精确换算用）。GPU 列保留原始口径：WLE = 3DMark Wild Life Extreme，SNL = 3DMark Steel Nomad Light（SOCPK 新版），"
                    "两者量纲不同，故不合并换算。同一颗 SoC 在不同机型上会有 ±10% 浮动（散热 / 内存频率 / 系统版本），表中取公开实测的常见区间中值。"
                    "逐条来源见 data\\soc.csv 的 source_url 列。",
    }
    dump("soc_all", tflat)


CONS_COLS = ["家用主机", "混合 / 掌机", "PC 掌机"]

# 世代（上=新） × 平台类型；每格最多 3 个家族（与其它表一致）
CONS_ROWS = [
    ("2024–2025 · 第 9 代半代", "PS5 Pro · Switch 2 · 新一代 PC 掌机", [
        ["PS5 Pro"], ["Nintendo Switch 2"], ["MSI Claw 8 AI+", "MSI Claw A1M", "ROG Ally X"]]),
    ("2023 · 第 9 代中期", "PS5 Slim · Zen4 掌机潮", [
        ["PS5 Slim"], ["—"], ["Lenovo Legion Go", "AYANEO 2S", "GPD Win 4"]]),
    ("2020–2022 · 第 9 代", "PS5 / Xbox Series · Steam Deck", [
        ["PS5", "Xbox Series X", "Xbox Series S"], ["—"], ["Steam Deck", "AYANEO (2021"]]),
    ("2017 · 第 8 代增强", "Xbox One X · Switch 首发", [
        ["Xbox One X"], ["Nintendo Switch"], ["—"]]),
    ("2016 · 第 8 代半代", "PS4 Pro · Xbox One S", [
        ["PS4 Pro", "Xbox One S"], ["—"], ["—"]]),
    ("2013 · 第 8 代", "PS4 / Xbox One 开局", [
        ["PS4", "Xbox One"], ["—"], ["—"]]),
]


def build_console():
    rows = read_csv("console.csv")
    if not rows:
        print("no console.csv")
        return
    items = []
    for r in rows:
        items.append({
            "platform": pick(r, "platform", "平台"),
            "vendor": pick(r, "vendor", "厂商"),
            "cpu": pick(r, "cpu", "CPU"),
            "gpu": pick(r, "gpu", "GPU"),
            "ts": num(pick(r, "ts_equiv", "ts", "time_spy_equiv")),
            "r23": num(pick(r, "cb_r23_equiv", "r23_equiv", "r23")),
            "note": pick(r, "notes", "note", "备注"),
        })
    by_key = {}
    for it in items:
        by_key[it["platform"].lower()] = it

    def find(key):
        k = key.lower()
        for p, it in by_key.items():
            if p.startswith(k):
                return it
        print("  !! console not found:", key)
        return None

    trows = []
    for label, sub, cell_keys in CONS_ROWS:
        cells = []
        for c, keys in zip(CONS_COLS, cell_keys):
            fams = []
            for k in keys:
                if k == "—":
                    continue
                it = find(k)
                if not it or not it["ts"]:
                    continue
                nm = it["platform"].split(" (")[0]
                fams.append({"family": nm, "color_score": it["ts"],
                             "variants": [{"name": nm, "suffix": "", "score": it["ts"], "est": True}]})
            fams.sort(key=lambda f: -f["color_score"])
            cells.append(fams[:3])
        trows.append({"label": label, "sub": sub, "cells": {"Console": cells}})

    tl = {
        "id": "console", "sheet_name": "游戏机·掌机",
        "title": "游戏机 / 掌机 · 世代 × 平台类型",
        "subtitle": "Time Spy 等效（GPU）· 同 PC 色标",
        "axis_label": "发售世代", "brand": "",
        "vendors": [{"name": "Console", "title": "主机 / 掌机（定制硬件，分数为等效值）", "cols": CONS_COLS}],
        "rows": trows,
        "footnote": "游戏机 / 掌机没有 PC 版 3DMark 与 Cinebench，表中的分是「同架构 PC 硬件的等效 Time Spy」：按 GPU 架构与 CU / 流处理器规模"
                    "映射到最接近的 RDNA2 / RDNA3 / Ampere PC 显卡，再取该卡的平均分（k = 990 TS/TFLOPS，架构系数 RDNA2 1.00 / GCN 0.71 / Ampere 0.75 / Maxwell 0.89）。"
                    "配色与其它表同一张绝对色标，所以 PS5 Pro（≈16530）是橙、Switch 2（≈2290）是青绿；带 ~ 为估算，量级可信、精度有限"
                    "（主机 API 更贴近金属，实际游戏表现通常好于等效分）。PC 掌机型号多，同代只列 3 台代表（按等效分降序）。",
    }
    dump("console", tl)


if __name__ == "__main__":
    if os.path.exists(os.path.join(DATA, "soc.csv")):
        build_soc()
    if os.path.exists(os.path.join(DATA, "console.csv")):
        build_console()
