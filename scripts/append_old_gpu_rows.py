#!/usr/bin/env python3
"""把 2000–2013 的老显卡行追加到现有桌面/移动显卡表底部。

现有表结构固定：最后一行是脚注，倒数第二行是空行；在空行前插入新行，
保留原有标题/图例/表头合并，重建脚注合并区。数据来自 data/extra_gpu_rows.json。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CPU-GPU-SoC_代际档位表_v2.xlsx"
CONFIG = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "extra_gpu_rows.json"

TIERS = [
    ("<1000", "FF1976D2"),
    ("1000–2000", "FF4FC3F7"),
    ("2000–4000", "FF4DB6AC"),
    ("4000–8000", "FF9CCC65"),
    ("8000–16000", "FFFDD835"),
    ("16000–32000", "FFEF6C00"),
    ("≥32000", "FFC62828"),
]
LIGHT_TEXT = {"FF1976D2", "FFEF6C00", "FFC62828"}


def tier_index(score: float) -> int:
    for i, limit in enumerate([1000, 2000, 4000, 8000, 16000, 32000]):
        if score < limit:
            return i
    return 6


def max_score(text: str):
    nums = [float(x.replace(",", "")) for x in re.findall(r"[~≈]?(\d[\d,]*)", text or "")]
    return max(nums) if nums else None


def write_row(ws, r: int, label: str, cells: list[str], last_col: int, template_row: int, height: float | None = None):
    src = ws.cell(row=template_row, column=1)
    a = ws.cell(row=r, column=1, value=label)
    a.font = Font(name=src.font.name, size=src.font.sz, bold=src.font.bold)
    a.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    a.fill = PatternFill("solid", fgColor="FFF2F7F4") if src.fill.fill_type else PatternFill()
    lines = len(label.split("\n"))
    for i, text in enumerate(cells):
        col = 2 + i
        tsrc = ws.cell(row=template_row, column=col)
        c = ws.cell(row=r, column=col, value=text or None)
        c.font = Font(name=tsrc.font.name, size=tsrc.font.sz, bold=tsrc.font.bold,
                      color=tsrc.font.color.rgb if tsrc.font.color else None)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if text:
            score = max_score(text)
            color = TIERS[tier_index(score)][1] if score is not None else "FFF2F7F4"
            c.fill = PatternFill("solid", fgColor=color)
            c.font = Font(name=tsrc.font.name, size=tsrc.font.sz, bold=tsrc.font.bold,
                          color="FFFFFFFF" if color in LIGHT_TEXT else "FF2A3546")
            lines = max(lines, len(text.split("\n")))
        else:
            c.fill = PatternFill("solid", fgColor="FFF2F7F4")
    ws.row_dimensions[r].height = height or min(240, max(30, 12 + 11.8 * lines))


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    wb = openpyxl.load_workbook(XLSX)
    for spec in config["sheets"]:
        ws = wb[spec["sheet"]]
        last_col = ws.max_column
        footnote_row = ws.max_row
        blank_row = footnote_row - 1
        n = len(spec["rows"])
        foot_text = spec.get("footnote") or ws.cell(row=footnote_row, column=1).value
        if str(ws.merged_cells.ranges).find(f"A{footnote_row}:") >= 0:
            pass
        # 拆掉脚注合并，插入后再重建
        for rng in list(ws.merged_cells.ranges):
            if rng.min_row == footnote_row:
                ws.unmerge_cells(str(rng))
        ws.insert_rows(blank_row, n)
        template = blank_row - 1
        for i, row in enumerate(spec["rows"]):
            write_row(ws, blank_row + i, row["label"], row["cells"], last_col, template, row.get("height"))
        new_foot = footnote_row + n
        ws.merge_cells(start_row=new_foot, start_column=1, end_row=new_foot, end_column=last_col)
        cell = ws.cell(row=new_foot, column=1, value=foot_text)
        cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        cell.font = Font(name="Times New Roman", size=8, color="FF344054")
        print("appended", n, "rows to", spec["sheet"], "footnote", new_foot)
    wb.save(XLSX)
    print("saved", XLSX)


if __name__ == "__main__":
    main()
