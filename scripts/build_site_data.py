#!/usr/bin/env python3
"""从成品 xlsx 抽取 GitHub Pages 站点数据（docs/data.json）。

只读 xlsx，不改表；排版与口径的事实全部以 xlsx 为准：
- 每张表：标题、图例、组头、列头、数据行、脚注、单元格底色
- 每个可检索条目：型号 / 变体、分数、是否估算、类别、代际行、档位列、绝对档位

单元格文字约定（见 HANDOFF.md §4）：名称行与分数行交替，以换行分隔；
同一行内的变体（RTX 5070/Ti、i9-14900/K/KF）以「/U+200B」分隔，
分数行与变体一一对应；没有分数的型号只列名称。
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CPU-GPU-SoC_代际档位表_v2.xlsx"
OUT = ROOT / "docs" / "data.js"
PKG_OUT = ROOT / "lib" / "data.json"

ZWSP = "\u200b"

# 绝对色标（与 xlsx 完全一致），下标 0 最弱
TIERS = [
    {"min": 0, "max": 1000, "color": "#1976D2", "label": "入门", "name": "第 1 档 · <1000"},
    {"min": 1000, "max": 2000, "color": "#4FC3F7", "label": "低端", "name": "第 2 档 · 1000–2000"},
    {"min": 2000, "max": 4000, "color": "#4DB6AC", "label": "中低端", "name": "第 3 档 · 2000–4000"},
    {"min": 4000, "max": 8000, "color": "#9CCC65", "label": "中端", "name": "第 4 档 · 4000–8000"},
    {"min": 8000, "max": 16000, "color": "#FDD835", "label": "中高端", "name": "第 5 档 · 8000–16000"},
    {"min": 16000, "max": 32000, "color": "#EF6C00", "label": "高端", "name": "第 6 档 · 16000–32000"},
    {"min": 32000, "max": 10**9, "color": "#C62828", "label": "旗舰", "name": "第 7 档 · ≥32000"},
]
COLOR_TO_TIER = {t["color"].lower(): i for i, t in enumerate(TIERS)}

# ruler 决定「谁能和谁比」：cpu 用 R23 多核，gpu 用 Time Spy
SHEETS = {
    "桌面GPU·NVIDIA": ("gpu", "桌面显卡", "NVIDIA", "3DMark Time Spy Graphics"),
    "桌面GPU·AMD": ("gpu", "桌面显卡", "AMD", "3DMark Time Spy Graphics"),
    "桌面GPU·Intel": ("gpu", "桌面显卡", "Intel", "3DMark Time Spy Graphics"),
    "桌面GPU·国产": ("gpu", "桌面显卡", "国产厂商", "3DMark Time Spy Graphics"),
    "移动GPU·NVIDIA": ("gpu", "移动显卡", "NVIDIA", "3DMark Time Spy Graphics"),
    "移动GPU·AMD": ("gpu", "移动显卡", "AMD", "3DMark Time Spy Graphics"),
    "移动GPU·Intel": ("gpu", "移动显卡", "Intel", "3DMark Time Spy Graphics"),
    "桌面CPU·Intel": ("cpu", "桌面 CPU", "Intel", "Cinebench R23 多核"),
    "桌面CPU·AMD": ("cpu", "桌面 CPU", "AMD", "Cinebench R23 多核"),
    "服务器CPU·Intel": ("cpu", "服务器 CPU", "Intel", "Cinebench R23 多核（单路）"),
    "服务器CPU·AMD": ("cpu", "服务器 CPU", "AMD", "Cinebench R23 多核（单路）"),
    "专业显卡·NVIDIA": ("gpu", "专业显卡", "NVIDIA", "3DMark Time Spy Graphics"),
    "专业显卡·AMD": ("gpu", "专业显卡", "AMD", "3DMark Time Spy Graphics"),
    "专业显卡·Intel": ("gpu", "专业显卡", "Intel", "3DMark Time Spy Graphics"),
    "计算卡·NVIDIA": ("gpu", "计算卡", "NVIDIA", "3DMark Time Spy Graphics"),
    "计算卡·AMD": ("gpu", "计算卡", "AMD", "3DMark Time Spy Graphics"),
    "计算卡·Intel": ("gpu", "计算卡", "Intel", "3DMark Time Spy Graphics"),
    "计算卡·华为": ("gpu", "计算卡", "华为", "无 Time Spy 成绩"),
    "移动CPU·Intel": ("cpu", "移动 CPU", "Intel", "Cinebench R23 多核"),
    "移动CPU·AMD": ("cpu", "移动 CPU", "AMD", "Cinebench R23 多核"),
    "手机SoC·高通": ("cpu", "手机 SoC", "高通", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·联发科": ("cpu", "手机 SoC", "联发科", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·苹果": ("cpu", "手机 SoC", "苹果", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·华为": ("cpu", "手机 SoC", "华为", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·三星": ("cpu", "手机 SoC", "三星", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·紫光展锐": ("cpu", "手机 SoC", "紫光展锐", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·谷歌": ("cpu", "手机 SoC", "谷歌", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "手机SoC·小米": ("cpu", "手机 SoC", "小米", "Geekbench 6 多核 ×0.95 → R23 等效"),
    "游戏机·掌机": ("gpu", "游戏机 / 掌机", "各平台", "同规格桌面硬件的 Time Spy 等效"),
}

DATA_START = {"游戏机·掌机": 7}  # 这张表多一行组头


def rgb(cell) -> str:
    fill = cell.fill
    if fill is None or fill.fill_type is None:
        return ""
    v = getattr(fill.start_color, "rgb", None)
    if isinstance(v, str) and len(v) == 8:
        return "#" + v[2:].lower()
    return ""


def clean(line: str) -> str:
    return line.replace(ZWSP, "").strip()


def cn_label(text: str) -> str:
    """显示层统一用「显卡」：GPU 三个字母和 CPU 太像，读起来容易串。

    文件名（CPU-GPU-SoC_... / CPU-GPU_...）保留原样，不做替换。
    """
    s = str(text)
    s = s.replace("CPU-GPU", "CPU-\x00")
    for src, dst in (
        ("桌面 GPU", "桌面显卡"),
        ("移动 GPU", "移动显卡"),
        ("国产 GPU", "国产显卡"),
        ("桌面GPU", "桌面显卡"),
        ("移动GPU", "移动显卡"),
        ("GPU 侧", "显卡侧"),
        ("GPU 单卡", "显卡单卡"),
        ("GPU 榜", "显卡榜"),
        ("CPU / GPU", "CPU / 显卡"),
        ("GPU / CPU", "显卡 / CPU"),
    ):
        s = s.replace(src, dst)
    s = s.replace("GPU", "显卡")
    return s.replace("\x00", "GPU")


SCORE_RE = re.compile(r"^[~≈]?\d[\d,]*(?:\.\d+)?(?:（[^）]*）)?$")


def split_variants(line: str) -> list[str]:
    """「/U+200B」是变体分隔符；没有它就整体算一个。"""
    if "/" + ZWSP in line:
        return [p.strip() for p in line.split("/" + ZWSP) if p.strip()]
    if ZWSP in line:
        return [p.strip() for p in line.split(ZWSP) if p.strip()]
    return [line.strip()] if line.strip() else []


def is_score_line(line: str) -> bool:
    parts = split_variants(line)
    return bool(parts) and all(SCORE_RE.match(p.strip()) for p in parts)


def parse_score(token: str) -> tuple[float | None, bool, str]:
    t = token.strip()
    est = t.startswith("~") or t.startswith("≈")
    t = t.lstrip("~≈")
    m = re.match(r"^([\d,]+(?:\.\d+)?)(（[^）]*）)?$", t)
    if not m:
        return None, est, ""
    note = m.group(2)[1:-1] if m.group(2) else ""
    return float(m.group(1).replace(",", "")), est, note


def tier_for(score: float) -> int:
    for i, t in enumerate(TIERS):
        if t["min"] <= score < t["max"]:
            return i
    return len(TIERS) - 1


def parse_cell(text: str) -> list[dict]:
    """单元格 → 家族列表。

    一个家族 = 一行名称 + 一行分数；名称行内用 ZWSP 并列的是同一家族的变体
    （RTX 5090/D V2/D）。没有分数的行按「 / 」拆成独立家族（国产卡的无分栏）。
    """
    lines = [ln for ln in text.split("\n") if ln.strip()]
    families: list[dict] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if is_score_line(line):
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            numeric_name = (
                re.match(r"^[\d,]+(?:\.\d+)?$", line.strip()) is not None
                and nxt.strip().startswith(("~", "≈"))
                and is_score_line(nxt)
            )
            if not numeric_name:
                i += 1
                continue
        tokens = split_variants(line)
        scores: list[str] = []
        if i + 1 < len(lines) and is_score_line(lines[i + 1]):
            scores = split_variants(lines[i + 1])
            i += 2
        else:
            i += 1

        if not scores and len(tokens) == 1 and " / " in tokens[0]:
            parts = [p.strip() for p in tokens[0].split(" / ") if p.strip()]
            vendor = parts[0].split(" ")[0]
            for idx, part in enumerate(parts):
                name = part if (idx == 0 or " " in part) else f"{vendor} {part}"
                families.append(
                    {"family": clean(name), "variants": [], "score": None, "best": None}
                )
            continue

        parsed = [parse_score(s) for s in scores]
        if len(parsed) != len(tokens):
            parsed = [(None, False, "") for _ in tokens]

        base = clean(tokens[0])
        variants = []
        for tok, (val, est, note) in zip(tokens, parsed):
            variants.append({"label": clean(tok), "score": val, "est": est, "note": note})

        scores_only = [v["score"] for v in variants if v["score"] is not None]
        best = max(scores_only) if scores_only else None
        base_score = variants[0]["score"] if variants else None
        families.append(
            {"family": base, "variants": variants, "score": base_score, "best": best}
        )
    return families


def entry_of(fam: dict) -> dict:
    """把家族展开成可检索条目：基础名 + 各种变体写法。"""
    base = fam["family"]
    aliases = []
    for v in fam["variants"]:
        label = v["label"]
        aliases.append(label)
        if label != base:
            aliases.append(f"{base}{label}")
            aliases.append(f"{base} {label}")
    if not aliases:
        aliases = [base]
    return {
        "name": base,
        "aliases": sorted(set(a for a in aliases if a and a != base)),
        "variants": [v for v in fam["variants"] if v["label"] != base],
        "score": fam["score"],
        "best": fam["best"] if fam["best"] is not None else fam["score"],
        "est": any(v["est"] for v in fam["variants"]),
        "note": next((v["note"] for v in fam["variants"] if v["note"]), ""),
    }


def read_sheet(ws) -> dict:
    ruler, platform, vendor, unit = SHEETS[ws.title]
    max_row, max_col = ws.max_row, ws.max_column

    raw_title = clean(str(ws.cell(row=1, column=1).value or ""))
    parts = [p for p in re.split(r"　+", raw_title) if p.strip()]
    title = parts[0] if parts else raw_title
    subtitle = " · ".join(parts[1:]) if len(parts) > 1 else ""

    legend = []
    for r in (2, 3):
        for c in range(2, max_col + 1):
            cell = ws.cell(row=r, column=c)
            if isinstance(cell.value, str) and cell.value.strip():
                col = rgb(cell)
                if col and col not in ("#ffffff", "#f2f7f4", "#e7ecf2", "#26314a", "#141b2b"):
                    legend.append({"range": clean(cell.value), "color": col})

    axis_label, head_row = "", 5
    for r in range(4, 7):
        c1 = ws.cell(row=r, column=1).value
        if isinstance(c1, str) and c1.strip():
            axis_label = clean(c1)
            head_row = r
            break

    merged_map = {}
    for rng in ws.merged_cells.ranges:
        if rng.min_row == head_row:
            merged_map[rng.min_col] = rng.max_col

    data_start = DATA_START.get(ws.title, 6)
    col_headers: list[list[str]] = [[] for _ in range(max_col - 1)]
    for r in range(head_row + 1, data_start):
        for c in range(2, max_col + 1):
            v = ws.cell(row=r, column=c).value
            if isinstance(v, str) and v.strip():
                col_headers[c - 2].append(clean(v))

    group_cells = []
    c = 2
    while c <= max_col:
        v = ws.cell(row=head_row, column=c).value
        span_end = merged_map.get(c, c)
        if isinstance(v, str) and v.strip():
            group_cells.append({"text": clean(v), "start": c - 2, "end": span_end - 2})
            c = span_end + 1
        else:
            c += 1

    rows = []
    footnote = ""
    for r in range(data_start, max_row + 1):
        vals = [ws.cell(row=r, column=c).value for c in range(1, max_col + 1)]
        texts = [v.strip() if isinstance(v, str) else "" for v in vals]
        if not any(texts):
            continue
        label = clean(texts[0])
        if not label:
            if any(texts[1:]):
                footnote = clean("\n".join(t for t in texts if t))
            continue
        if not any(texts[1:]) and len(label) > 40:
            footnote = label
            continue
        row_label, _, row_sub = label.partition("\n")
        cells = []
        for c in range(2, max_col + 1):
            text = texts[c - 1]
            cells.append(
                {
                    "text": clean(text),
                    "color": rgb(ws.cell(row=r, column=c)),
                    "families": parse_cell(text) if text else [],
                }
            )
        rows.append({"label": row_label, "sub": row_sub, "cells": cells})

    # 裁掉尾部全空的列（苹果表 6 列宽、只用到 3 列）：空底色不算使用
    used = 0
    for row in rows:
        for ci, cell in enumerate(row["cells"]):
            if cell["text"] or cell["families"]:
                used = max(used, ci + 1)
    for ci, header in enumerate(col_headers):
        if header:
            used = max(used, ci + 1)
    if used:
        for row in rows:
            row["cells"] = row["cells"][:used]
        col_headers = col_headers[:used]
        group_cells = [g for g in group_cells if g["start"] < used]
        for g in group_cells:
            g["end"] = min(g["end"], used - 1)

    if not footnote:
        best = ""
        for r in range(data_start, max_row + 1):
            for c in range(1, max_col + 1):
                v = ws.cell(row=r, column=c).value
                if isinstance(v, str) and len(clean(v)) > len(best):
                    best = clean(v)
        footnote = best

    return {
        "id": ws.title,
        "name": cn_label(ws.title),
        "ruler": ruler,
        "platform": platform,
        "vendor": vendor,
        "unit": unit,
        "title": cn_label(title),
        "subtitle": cn_label(subtitle),
        "axisLabel": cn_label(axis_label),
        "legend": legend,
        "groups": [{"text": cn_label(g["text"]), "start": g["start"], "end": g["end"]} for g in group_cells],
        "colHeaders": [cn_label("\n".join(h)) for h in col_headers],
        "rows": [
            {
                "label": cn_label(row["label"]),
                "sub": cn_label(row["sub"]),
                "cells": [
                    {
                        "text": cn_label(cell["text"]),
                        "color": cell["color"],
                        "families": cell["families"],
                    }
                    for cell in row["cells"]
                ],
            }
            for row in rows
        ],
        "footnote": cn_label(footnote),
    }


def read_notes(ws) -> list[dict]:
    notes = []
    for r in range(1, ws.max_row + 1):
        k = ws.cell(row=r, column=1).value
        v = ws.cell(row=r, column=2).value
        if isinstance(k, str) and k.strip():
            notes.append({"key": cn_label(clean(k)), "value": cn_label(clean(str(v or "")))})
    return notes


def main() -> None:
    wb = openpyxl.load_workbook(XLSX)
    sheets, entries, warnings = [], [], []

    for ws in wb.worksheets:
        if ws.title not in SHEETS:
            continue
        sheet = read_sheet(ws)
        sheets.append(sheet)
        for ri, row in enumerate(sheet["rows"]):
            for ci, cell in enumerate(row["cells"]):
                col_label = (
                    sheet["colHeaders"][ci].replace("\n", " ")
                    if ci < len(sheet["colHeaders"])
                    else ""
                )
                for fam in cell["families"]:
                    e = entry_of(fam)
                    e.update(
                        {
                            "sheet": sheet["name"],
                            "sheetId": sheet["id"],
                            "ruler": sheet["ruler"],
                            "platform": sheet["platform"],
                            "vendor": sheet["vendor"],
                            "row": row["label"],
                            "rowSub": row["sub"],
                            "rowIndex": ri,
                            "colIndex": ci,
                            "col": col_label,
                            "tier": tier_for(e["best"]) if e["best"] is not None else None,
                        }
                    )
                    if e["score"] is None:
                        warnings.append(f'{sheet["id"]} / {row["label"]} / {cell["text"][:30]}')
                    entries.append(e)

    # 同一张表内同名的保留分数最高的一条；不同表同名要都留着
    # （桌面 RTX 4060 与移动 RTX 4060 是两张表里的两条数据，不能互相覆盖）
    best: dict[str, dict] = {}
    for e in entries:
        key = e["name"].lower() + "|" + e["sheetId"]
        cur = best.get(key)
        if cur is None or (e["score"] or -1) > (cur["score"] or -1):
            best[key] = e
    entries = sorted(
        best.values(),
        key=lambda e: (e["best"] is not None, e["best"] or 0),
        reverse=True,
    )

    payload = {
        "generatedAt": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "source": XLSX.name,
        "tiers": TIERS,
        "units": {
            "cpu": "Cinebench R23 多核（手机 SoC 为 Geekbench 6 多核 ×0.95 折算）",
            "gpu": "3DMark Time Spy Graphics（游戏机为等效分）",
        },
        "notes": read_notes(wb["说明"]) if "说明" in wb.sheetnames else [],
        "sheets": sheets,
        "entries": entries,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pkg = {
        "generatedAt": payload["generatedAt"],
        "source": payload["source"],
        "tiers": TIERS,
        "units": payload["units"],
        "entries": entries,
    }
    PKG_OUT.parent.mkdir(parents=True, exist_ok=True)
    PKG_OUT.write_text(
        json.dumps(pkg, ensure_ascii=False, separators=(",", ":")), "utf-8"
    )

    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    OUT.write_text(
        "/* 由 scripts/build_site_data.py 从 xlsx 生成，勿手改 */\n"
        f"window.GPU_CPU_DATA = {body};\n",
        "utf-8",
    )

    scored = sum(1 for e in entries if e["score"] is not None)
    print(f"sheets: {len(sheets)}")
    print(f"entries: {len(entries)} (scored {scored}, unscored {len(entries) - scored})")
    print(f"output: {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
    if warnings:
        print(f"unscored cells: {len(warnings)}")
        for w in warnings[:10]:
            print("  ", w)


if __name__ == "__main__":
    main()
