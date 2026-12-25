#!/usr/bin/env python3
"""往现有 xlsx 单元格里补型号（不改行/列结构）。

输入 JSON：data/audit/additions_*.json
[
  {"sheet":"桌面CPU·AMD","row":"2022 · Zen 4","col":"R7",
   "items":[["R7 7700X3D","17885"]],"mode":"append"}   # mode: append | sorted
]
- row 按 A 列首行 startsWith 匹配；col 按第 5 行表头精确匹配。
- 每个 item 是 [型号行, 分数行]；分数行可带 ~ 前缀或用 / 分隔变体。
- 写完自动按分数重刷该格填充色，并按行内最大行数抬高行高。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CPU-GPU-SoC_代际档位表_v2.xlsx"

TIERS = ["FF1976D2", "FF4FC3F7", "FF4DB6AC", "FF9CCC65", "FFFDD835", "FFEF6C00", "FFC62828"]
LIGHT = {"FF1976D2", "FFEF6C00", "FFC62828"}


def tier_index(score: float) -> int:
    for i, limit in enumerate([1000, 2000, 4000, 8000, 16000, 32000]):
        if score < limit:
            return i
    return 6


def recolor(cell) -> None:
    if not isinstance(cell.value, str):
        return
    nums = []
    for line in cell.value.split("\n"):
        t = line.strip()
        if re.fullmatch(r"~?\d[\d,]*(?:\s*/\s*~?\d[\d,]*)*", t):
            nums += [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", t)]
    if not nums:
        return
    color = TIERS[tier_index(max(nums))]
    cell.fill = PatternFill("solid", fgColor=color)
    cell.font = Font(name=cell.font.name, size=cell.font.sz, bold=cell.font.bold,
                     color="FFFFFFFF" if color in LIGHT else "FF2A3546")


def pair_key(pair) -> int:
    m = re.search(r"\d[\d,]*", pair[1])
    return int(m.group().replace(",", "")) if m else 0


def norm(s: str) -> str:
    return s.replace("\u200b", "").strip()


def add_to_cell(ws, row: int, col: int, items, mode: str) -> None:
    cell = ws.cell(row=row, column=col)
    text = cell.value or ""
    lines = [l for l in text.split("\n") if l.strip() != ""]
    if len(lines) % 2 != 0:
        raise SystemExit(f"odd lines at {ws.title}!{cell.coordinate}: {text!r}")
    pairs = [(lines[i], lines[i + 1]) for i in range(0, len(lines), 2)]
    for it in items:
        if any(norm(p[0]) == norm(it[0]) for p in pairs):
            print("  already there:", it[0], "in", ws.title, cell.coordinate)
            continue
        pairs.append((it[0], it[1]))
    if mode == "sorted":
        pairs.sort(key=pair_key)
    cell.value = "\n".join(a + "\n" + b for a, b in pairs)
    cell.alignment = cell.alignment.copy(wrap_text=True)
    if cell.fill.fill_type is None:
        cell.fill = PatternFill("solid", fgColor="FFF2F7F4")
    recolor(cell)


def fix_height(ws, row: int) -> None:
    lines = 1
    for c in range(1, ws.max_column + 1):
        v = ws.cell(row=row, column=c).value
        if isinstance(v, str):
            lines = max(lines, len([x for x in v.split("\n") if x.strip() != ""]))
    need = round(lines * 15.1, 1)
    old = ws.row_dimensions[row].height or 0
    if need > old:
        ws.row_dimensions[row].height = need


def main() -> None:
    wb = openpyxl.load_workbook(XLSX)
    files = sorted((ROOT / "data" / "audit").glob("additions_*.json"))
    total = 0
    touched_rows = set()
    touched_sheets = set()
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        for spec in data:
            ws = wb[spec["sheet"]]
            headers = {str(ws.cell(row=5, column=c).value).strip(): c for c in range(2, ws.max_column + 1)}
            col = headers.get(spec["col"].strip())
            if not col:
                raise SystemExit(f"column not found: {spec['col']} in {spec['sheet']} ({list(headers)})")
            rows = [r for r in range(6, ws.max_row)
                    if isinstance(ws.cell(row=r, column=1).value, str)
                    and str(ws.cell(row=r, column=1).value).split("\n")[0].strip() == spec["row"].strip()]
            if len(rows) != 1:
                raise SystemExit(f"row match {len(rows)} for {spec['row']!r} in {spec['sheet']}")
            r = rows[0]
            add_to_cell(ws, r, col, spec["items"], spec.get("mode", "append"))
            touched_rows.add((spec["sheet"], r))
            touched_sheets.add(spec["sheet"])
            total += len(spec["items"])
            print(f"{spec['sheet']} r{r} c{col}: +{len(spec['items'])} {[i[0] for i in spec['items']]}")
    for sheet, r in touched_rows:
        fix_height(wb[sheet], r)
    wb.save(XLSX)
    print("added", total, "items; files", [f.name for f in files])


if __name__ == "__main__":
    main()
