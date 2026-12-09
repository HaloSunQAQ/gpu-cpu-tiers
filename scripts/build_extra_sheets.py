#!/usr/bin/env python3
"""把 data/extra_sheets.json 里的表写进成品 xlsx（专业显卡 / 服务器 CPU）。

只用于结构性扩表：按代际分组、按分数阈值落列、统一色标与版式。
改完记得跑 scripts/build_site_data.py 重新生成站点与 npm 数据。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CPU-GPU-SoC_代际档位表_v2.xlsx"
CONFIG = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "extra_sheets.json"

TIERS = [
    ("<1000", "FF1976D2"),
    ("1000–2000", "FF4FC3F7"),
    ("2000–4000", "FF4DB6AC"),
    ("4000–8000", "FF9CCC65"),
    ("8000–16000", "FFFDD835"),
    ("16000–32000", "FFEF6C00"),
    ("≥32000", "FFC62828"),
]
LIGHT_TEXT = {"FF1976D2", "FFEF6C00", "FFC62828", "FF141B2B"}


def tier_index(score: float) -> int:
    if score >= 32000:
        return 6
    if score >= 16000:
        return 5
    if score >= 8000:
        return 4
    if score >= 4000:
        return 3
    if score >= 2000:
        return 2
    if score >= 1000:
        return 1
    return 0


def years_of(value) -> list[int]:
    if isinstance(value, int):
        return [value]
    return [int(x) for x in re.findall(r"\d{4}", str(value))] or [0]


def cell_text(model: dict) -> str:
    score = model.get("score")
    if score is None:
        return model["model"]
    mark = "~" if model.get("est") else ""
    return f'{model["model"]}\n{mark}{int(round(score))}'


def max_score_in(text: str) -> float | None:
    nums = [float(x.replace(",", "")) for x in re.findall(r"[~≈]?(\d[\d,]*)", text)]
    return max(nums) if nums else None


def write_sheet(wb, spec: dict) -> openpyxl.worksheet.worksheet.Worksheet:
    name = spec["name"]
    if name in wb.sheetnames:
        if spec.get("replace"):
            del wb[name]
        else:
            raise SystemExit(f"sheet already exists: {name}")

    unscored = bool(spec.get("unscored"))
    models = list(spec["models"]) if unscored else [m for m in spec["models"] if m.get("score") is not None]
    groups: dict[str, list[dict]] = {}
    for m in models:
        groups.setdefault(m["arch"], []).append(m)

    thresholds = spec["thresholds"]  # e.g. [16000, 8000, 4000] -> 4 columns
    ncols = len(spec["columns"])
    max_per_cell = spec.get("maxPerCell", 3)

    rows = []
    for arch, items in groups.items():
        cells = [[] for _ in range(ncols)]
        for m in items:
            if m.get("score") is None:
                if not unscored:
                    continue
                cells[ncols - 1].append(m)
                continue
            s = float(m["score"])
            if s >= thresholds[0]:
                idx = 0
            elif s >= thresholds[1]:
                idx = 1
            elif s >= thresholds[2]:
                idx = 2
            else:
                idx = 3
            cells[idx].append(m)
        for ci, lst in enumerate(cells):
            lst.sort(key=lambda x: (x.get("score") is None, x.get("score") or 0))
            if len(lst) > max_per_cell:
                cells[ci] = lst[-max_per_cell:]
        year_min = min(min(years_of(m["year"])) for m in items)
        year_max = max(max(years_of(m["year"])) for m in items)
        span = f"{year_min}" if year_min == year_max else f"{year_min}–{year_max}"
        rows.append((arch, span, cells))
    rows.sort(key=lambda r: int(re.findall(r"\d{4}", r[1])[0]), reverse=True)

    after = spec.get("after")
    index = wb.sheetnames.index(after) + 1 if after in wb.sheetnames else len(wb.sheetnames)
    ws = wb.create_sheet(name, index)

    last_col = ncols + 1
    ws.sheet_view.showGridLines = False

    # 标题
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    c = ws.cell(row=1, column=1, value=f'\u3000\u3000{spec["title"]}\u3000\u3000{spec.get("subtitle", "")}')
    c.font = Font(name="Times New Roman", size=14, bold=True, color="FFFFFFFF")
    c.fill = PatternFill("solid", fgColor="FF141B2B")
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 34

    # 图例
    a2 = ws.cell(row=2, column=1, value="跑分档位（全表统一）→")
    a2.font = Font(name="Times New Roman", size=10, bold=True, color="FF44506A")
    for i, (label, color) in enumerate(TIERS[:4]):
        cell = ws.cell(row=2, column=2 + i, value=label)
        cell.fill = PatternFill("solid", fgColor=color)
        cell.font = Font(name="Times New Roman", size=10, bold=True,
                         color="FFFFFFFF" if color in LIGHT_TEXT else "FF2A3546")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i, (label, color) in enumerate(TIERS[4:]):
        cell = ws.cell(row=3, column=2 + i, value=label)
        cell.fill = PatternFill("solid", fgColor=color)
        cell.font = Font(name="Times New Roman", size=10, bold=True,
                         color="FFFFFFFF" if color in LIGHT_TEXT else "FF2A3546")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 20

    # 轴 + 组头
    ws.merge_cells(start_row=4, start_column=1, end_row=5, end_column=1)
    a4 = ws.cell(row=4, column=1, value=spec.get("axis", "代际 / 架构"))
    a4.font = Font(name="Times New Roman", size=10, bold=True, color="FFFFFFFF")
    a4.fill = PatternFill("solid", fgColor="FF141B2B")
    a4.alignment = Alignment(horizontal="center", vertical="center")

    ws.merge_cells(start_row=4, start_column=2, end_row=4, end_column=last_col)
    g4 = ws.cell(row=4, column=2, value=spec["group"])
    g4.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFFFF")
    g4.fill = PatternFill("solid", fgColor=spec.get("groupColor", "FF5E8F00"))
    g4.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[4].height = 18

    for i, label in enumerate(spec["columns"]):
        cell = ws.cell(row=5, column=2 + i, value=label)
        cell.font = Font(name="Times New Roman", size=9, bold=True, color="FF2A3546")
        cell.fill = PatternFill("solid", fgColor="FFE7ECF2")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[5].height = 26

    # 数据
    for ri, (arch, span, cells) in enumerate(rows):
        r = 6 + ri
        label = ws.cell(row=r, column=1, value=f"{arch}\n{span}")
        label.font = Font(name="Times New Roman", size=9, bold=True, color="FF2A3546")
        label.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        line_count = 2
        for ci, lst in enumerate(cells):
            text = "\n".join(cell_text(m) for m in lst)
            cell = ws.cell(row=r, column=2 + ci, value=text or None)
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            if text:
                score = None if (unscored and ci == ncols - 1) else max_score_in(text)
                color = TIERS[tier_index(score)][1] if score is not None else "FFF2F7F4"
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = Font(name="Times New Roman", size=8, bold=True,
                                 color="FFFFFFFF" if color in LIGHT_TEXT else "FF2A3546")
                line_count = max(line_count, len(text.split("\n")))
            else:
                cell.fill = PatternFill("solid", fgColor="FFF2F7F4")
        ws.row_dimensions[r].height = min(240, max(30, 12 + 11.8 * line_count))

    # 脚注
    foot_row = 6 + len(rows)
    ws.merge_cells(start_row=foot_row, start_column=1, end_row=foot_row, end_column=last_col)
    foot = ws.cell(row=foot_row, column=1, value=spec.get("footnote", ""))
    foot.font = Font(name="Times New Roman", size=8, bold=False, color="FF344054")
    foot.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws.row_dimensions[foot_row].height = max(30, min(160, 14 + 12 * (len(spec.get("footnote", "")) // 55 + 1)))

    ws.column_dimensions["A"].width = 26
    for i in range(ncols):
        ws.column_dimensions[get_column_letter(2 + i)].width = spec.get("colWidth", 18)
    return ws




def drop_intel_pro_column(wb) -> None:
    """把桌面 Intel 表最后一列「工作站 Pro」移走，专业卡改放独立表。"""
    ws = wb["桌面GPU·Intel"]
    refs = {str(r) for r in ws.merged_cells.ranges}
    for ref in ("A1:E1", "B4:E4", "A9:E9"):
        if ref in refs:
            ws.unmerge_cells(ref)
    ws.delete_cols(5, 1)
    ws.merge_cells("A1:D1")
    ws.merge_cells("B4:D4")
    ws.merge_cells("A9:D9")
    old = ws["A9"].value or ""
    new = old.replace(
        "快照；Pro B50/B60/B70 为榜单外补充，B70 仅单一榜单来源、待交叉验证",
        "快照；专业卡见「专业显卡·Intel」",
    )
    ws["A9"] = new

def main() -> None:
    if not CONFIG.exists():
        print(f"missing {CONFIG}")
        sys.exit(1)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    backup = Path(os.environ["TEMP"]) / "gpu-v2-before-extra.xlsx"
    shutil.copyfile(XLSX, backup)

    wb = openpyxl.load_workbook(XLSX)
    for name in config.get("dropSheets", []):
        if name in wb.sheetnames:
            del wb[name]
            print("dropped sheet", name)
    if config.get("dropIntelPro"):
        drop_intel_pro_column(wb)
        print("dropped Intel Pro column")
    for spec in config["sheets"]:
        write_sheet(wb, spec)
        print("added", spec["name"])
    wb.save(XLSX)
    print("saved", XLSX, "backup", backup)


if __name__ == "__main__":
    main()
