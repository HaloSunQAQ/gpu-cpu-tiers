# -*- coding: utf-8 -*-
"""Build the extra v2 tables (Intel Arc, 国产 GPU, SoC, consoles) from data\\*.csv."""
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
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(str(v).strip().replace("~", "").replace(",", ""))
    except (TypeError, ValueError):
        return None


def fam(name, score, est=False):
    return {"family": name, "color_score": score,
            "variants": [{"name": name, "suffix": "", "score": score, "est": est}]}


def dump(tid, tbl):
    with open(os.path.join(GEN2, tid + ".json"), "w", encoding="utf-8") as f:
        json.dump(tbl, f, ensure_ascii=False, indent=1)
    print("wrote", tid)


# ---------------------------------------------------------------- Intel Arc gpu
def build_intel():
    rows = read_csv("gpu_intel_cn.csv") or []
    desk = [r for r in rows if r["vendor"] == "Intel" and "移动" not in r["name"]
            and "核显" not in r["name"]]
    mob = [r for r in rows if r["vendor"] == "Intel" and ("移动" in r["name"] or "核显" in r["name"])]

    def pick(items, *keys):
        return [r for r in items if any(k in r["name"] for k in keys)]

    def cell(items, label, est=False):
        out = []
        for r in items:
            s = num(r["ts_graphics"])
            if s is None:
                continue
            nm = r["name"].replace("Intel Arc Pro", "Pro").replace("Intel Arc", "Arc").replace("Intel ", "")
            out.append({"name": nm, "suffix": "", "score": s, "est": est})
        if not out:
            return []
        return [{"family": label, "color_score": max(o["score"] for o in out),
                 "variants": out}]

    d22 = [r for r in desk if r["arch"].startswith("Alchemist")]
    d24 = [r for r in desk if r["arch"].startswith("Battlemage")]
    t = {
        "id": "gpu_desktop_intel",
        "sheet_name": "桌面GPU·Intel",
        "title": "桌面 GPU · Intel Arc · 代际 × 档位",
        "subtitle": "Time Spy 显卡分 · 2022–2026",
        "axis_label": "代际 / 架构",
        "brand": "Intel",
        "band_legend": True,
        "vendors": [{"name": "Intel", "title": "INTEL ARC",
                     "cols": ["旗舰 70 系", "主流 50 系", "入门 30 系", "工作站 Pro"]}],
        "rows": [
            {"label": "Alchemist (DG2)", "sub": "2022–2023 · Xe-HPG · A770 16GB / A750",
             "cells": {"Intel": [
                 cell(pick(d22, "A770"), "A770"),
                 cell(pick(d22, "A750", "A580"), "A750/A580"),
                 cell(pick(d22, "A380", "A310"), "A380/A310"),
                 cell(pick(d22, "Pro A"), "Pro A60/A50/A40"),
             ]}},
            {"label": "Battlemage (BMG-G21)", "sub": "2024–2026 · Xe2 · B580 12GB / B570",
             "cells": {"Intel": [
                 cell(pick(d24, "B580"), "B580"),
                 cell(pick(d24, "B570"), "B570"),
                 [],
                 cell(pick(d24, "Pro B"), "Pro B70/B60/B50"),
             ]}},
        ],
        "footnote": "口径：3DMark Time Spy 显卡分（topcpu.net 桌面 GPU 榜 2026-11 快照；Pro B50/B60/B70 为榜单外补充，"
                    "B70 仅单一榜单来源、待交叉验证）。Intel 的桌面独显只有 Arc A 系（2022 Alchemist）与 B 系（2024 Battlemage）两代，"
                    "Celestial 独立显卡尚未发布；表中不含核显（核显见「移动GPU·Intel」）。",
    }
    dump("gpu_desktop_intel", t)

    m20 = [r for r in mob if r["arch"].startswith("Xe-LP")]
    m22 = [r for r in mob if r["arch"].startswith("Alchemist")]
    m24 = [r for r in mob if r["arch"].startswith("Xe2-LPG")]
    m25 = [r for r in mob if r["arch"].startswith("Xe-LPG+")]
    m26 = [r for r in mob if r["arch"].startswith("Xe3")]
    tm = {
        "id": "gpu_mobile_intel",
        "sheet_name": "移动GPU·Intel",
        "title": "移动 GPU · Intel · 代际 × 档位",
        "subtitle": "3DMark Time Spy 显卡分 · 2020–2026",
        "axis_label": "代际 / 架构",
        "brand": "Intel",
        "vendors": [{"name": "Intel", "title": "INTEL",
                     "cols": ["独显 旗舰", "独显 主流", "独显 入门", "核显 高", "核显 中"]}],
        "rows": [
            {"label": "Xe-LP (DG1)", "sub": "2020 · Iris Xe MAX 移动独显",
             "cells": {"Intel": [cell(m20, "Iris Xe MAX"), [], [], [], []]}},
            {"label": "Alchemist (DG2)", "sub": "2022 · Arc A770M / A730M / A550M / A370M / A350M",
             "cells": {"Intel": [cell(pick(m22, "A770M"), "A770M"),
                                 cell(pick(m22, "A730M", "A550M"), "A730M/A550M"),
                                 cell(pick(m22, "A370M", "A350M"), "A370M/A350M"),
                                 [], []]}},
            {"label": "Xe2-LPG (Lunar Lake)", "sub": "2024 · Arc 140V / 130V 核显",
             "cells": {"Intel": [[], [], [], cell(pick(m24, "140V"), "140V"),
                                 cell(pick(m24, "130V"), "130V")]}},
            {"label": "Xe-LPG+ (Arrow Lake-H)", "sub": "2025 · Arc 140T / 130T 核显",
             "cells": {"Intel": [[], [], [], cell(pick(m25, "140T"), "140T"),
                                 cell(pick(m25, "130T"), "130T")]}},
            {"label": "Xe3 (Panther Lake)", "sub": "2026 · Arc B390 / B370 核显（B390 亦用于掌机）",
             "cells": {"Intel": [[], [], [], cell(pick(m26, "B390"), "B390"),
                                 cell(pick(m26, "B370"), "B370")]}},
        ],
        "footnote": "口径：3DMark Time Spy 显卡分。核显共享系统内存、分数随整机功耗释放浮动（Notebookcheck 与 topcpu 差 3–5%）。"
                    "独显行只列 2020–2022 的 DG1/DG2 移动独显；2023 年起 Intel 笔记本已无新独显，只有核显迭代。",
    }
    dump("gpu_mobile_intel", tm)


# ---------------------------------------------------------------- 国产 gpu (flat)
def cn_vendor(r):
    """国产表用具体厂商名，别让"其他"混进厂商列。"""
    v = (r.get("vendor") or "").strip()
    n = r.get("name") or ""
    if v and v != "其他":
        return v
    for kw, lab in (("砺算", "砺算科技"), ("格兰菲", "格兰菲"), ("芯动", "芯动科技"),
                    ("天数", "天数智芯"), ("兆芯", "兆芯")):
        if kw in n:
            return lab
    return "其他"


def build_cn():
    rows = read_csv("gpu_intel_cn.csv") or []
    out = []
    for r in rows:
        if r["vendor"] == "Intel":
            continue
        s = num(r["ts_graphics"])
        tot = num(r["ts_total"])
        note = r["notes"]
        if s is None and tot is not None:
            score_txt = f"≈{int(tot)}（总分）"
            s = tot
        elif s is None:
            score_txt = "—"
        else:
            score_txt = str(int(s))
        if s is None:
            reason = note.split("：")[-1].strip()
            reason = reason.replace("无公开 Time Spy", "无公开成绩").replace("无法运行 Time Spy", "跑不了")
            why = f"无 Time Spy · {reason[:30]}"
        else:
            why = "可跑 Time Spy"
        out.append({
            "name": r["name"],
            "vendor": cn_vendor(r),
            "arch": r["arch"],
            "year": r["launch_year"],
            "score": score_txt,
            "_sort": s if s is not None else -1,
            "vram": r["vram_gb"],
            "tdp": r["tdp_w"],
            "note": why,
        })
    out.sort(key=lambda x: -x["_sort"])
    t = {
        "id": "gpu_desktop_cn",
        "kind": "flat",
        "sheet_name": "桌面GPU·国产",
        "title": "桌面 GPU · 国产厂商 · Time Spy 逐卡清单",
        "subtitle": "摩尔线程 · 景嘉微 · 砺算 · 芯动 · 格兰菲 · 天数",
        "brand": "摩尔线程",
        "cols": [
            {"key": "name", "label": "型号", "width": 30},
            {"key": "vendor", "label": "厂商", "width": 11},
            {"key": "arch", "label": "架构", "width": 18},
            {"key": "year", "label": "年份", "center": True, "width": 8},
            {"key": "score", "label": "Time Spy 显卡分", "band": True, "center": True, "width": 15},
            {"key": "vram", "label": "显存 GB", "center": True, "width": 9},
            {"key": "tdp", "label": "功耗 W", "center": True, "width": 8},
            {"key": "note", "label": "能否跑 Time Spy / 备注", "width": 34},
        ],
        "rows": out,
        "footnote": "说明：这张表按产品逐卡排列，不按档位矩阵——国产 GPU 型号少、档位未形成梯队，扁平清单更如实。"
                    "Time Spy 需要 DirectX 12：景嘉微全系（JM9/JM11）只到 DX11，砺算 7G100 是国产里目前唯一有可信 Time Spy 显卡分的产品（7582）；"
                    "摩尔线程 S80 3452（总分 3783）需 PES 270.90+ alpha 驱动才支持 DX12。"
                    "网传「S90 Time Spy 11800」「JM11 Fire Strike 32000」「S4000 超 RTX4090 15%」均无一手来源，不采用。",
    }
    dump("gpu_desktop_cn", t)


def main():
    build_intel()
    if os.path.exists(os.path.join(DATA, "gpu_intel_cn.csv")):
        build_cn()


if __name__ == "__main__":
    main()
