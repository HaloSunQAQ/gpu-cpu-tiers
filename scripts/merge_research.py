#!/usr/bin/env python3
"""把 data/research 下的补档 JSON 合并进 data/extra_sheets.json。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "data" / "extra_sheets.json"
RESEARCH = ROOT / "data" / "research"

SOURCES = {
    "专业显卡·NVIDIA": "pro-nv.json",
    "专业显卡·AMD": "pro-amd.json",
    "服务器CPU·Intel": "xeon-old.json",
    "服务器CPU·AMD": "opteron-old.json",
}

SUBTITLES = {
    "专业显卡·NVIDIA": "Time Spy 显卡分 · 2000–2026",
    "专业显卡·AMD": "Time Spy 显卡分 · 2000–2026",
    "服务器CPU·Intel": "Cinebench R23 多核 · 单路 · 2000–2024",
    "服务器CPU·AMD": "Cinebench R23 多核 · 单路 · 2000–2024",
}

FOOTNOTES = {
    "专业显卡·NVIDIA": "口径：3DMark Time Spy Graphics 显卡分（桌面单卡，不是整机总分）。列按绝对分切：≥16000 旗舰 / 8000–16000 高端 / 4000–8000 主流 / <4000 入门；带 ~ 为同芯片消费卡/旧版 3DMark/PassMark 折算的估算——2000–2015 的专业卡跑不了 Time Spy，只能作档位参考，二手价格与成色才是主要变量。列是本表内的相对定位，颜色才是全站绝对档位。",
    "专业显卡·AMD": "口径：同 NVIDIA 专业卡表。2000–2015 的 FireGL/FirePro 跑不了 Time Spy，分数按同芯片消费卡（TS≈FS×0.339）或 PassMark×1.15 折算，带 ~；W6400 为真实值。二手入门卡（W2100/W4100/WX 3100 等）也收进来，方便按预算捡卡。列是本表内定位，颜色是绝对档位。",
    "服务器CPU·Intel": "口径：Cinebench R23 多核，单路（1P）。列按绝对分切：≥70000 旗舰 / 40000–70000 高端 / 18000–40000 主流 / <18000 入门；带 ~ 为按同架构、R15/R20/PassMark 外推的估算——2000–2013 的 Xeon 没有 R23，只能看档位。E5 v3/v4 的 ES/魔改 X99 会明显偏高；服务器分数跨实验室差异约 ±15%。列是本表内定位，颜色是绝对档位。",
    "服务器CPU·AMD": "口径：Cinebench R23 多核，单路（1P）。列按绝对分切：≥70000 旗舰 / 40000–70000 高端 / 18000–40000 主流 / <18000 入门；带 ~ 为按每核·GHz 系数外推的估算。既有 Opteron 行沿用 PassMark÷2 口径，比真实 R23 低约 20–25%，新补型号为保持排序一致沿用同口径；R23 有 128 核/256 线程上限，不采用双路分÷2。列是本表内定位，颜色是绝对档位。",
}


def norm_name(s: str) -> str:
    return str(s).strip().lower().replace(" ", "")


def main():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg.pop("dropSheets", None)
    cfg.pop("dropIntelPro", None)
    sheets = {s["name"]: s for s in cfg["sheets"]}

    for name, fname in SOURCES.items():
        path = RESEARCH / fname
        if not path.exists():
            print("skip missing", path)
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        sheet = sheets[name]
        existing = {norm_name(m["model"]) for m in sheet["models"]}
        added = 0
        for m in data:
            if m.get("score") is None:
                continue
            if norm_name(m["model"]) in existing:
                continue
            arch = str(m.get("arch", "")).strip()
            if name == "服务器CPU·AMD" and arch.startswith("Opteron Interlagos"):
                arch = "Opteron Interlagos / Abu Dhabi (2011–2014)"
            if name == "服务器CPU·AMD" and arch == "Opteron Bulldozer / Piledriver":
                arch = "Opteron Interlagos / Abu Dhabi (2011–2014)"
            sheet["models"].append({
                "arch": arch,
                "year": m.get("year"),
                "model": m["model"],
                "score": m["score"],
                "est": bool(m.get("est", True)),
            })
            existing.add(norm_name(m["model"]))
            added += 1
        sheet["replace"] = True
        sheet["subtitle"] = SUBTITLES[name]
        sheet["footnote"] = FOOTNOTES[name]
        print(name, "+", added, "total", len(sheet["models"]))

    # 既有 Opteron Bulldozer 行并入新行，避免同一代两行
    amd = sheets["服务器CPU·AMD"]
    for m in amd["models"]:
        if m.get("arch") == "Opteron Bulldozer / Piledriver":
            m["arch"] = "Opteron Interlagos / Abu Dhabi (2011–2014)"
    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("config saved")


if __name__ == "__main__":
    main()
