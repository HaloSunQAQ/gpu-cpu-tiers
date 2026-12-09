#!/usr/bin/env python3
"""把终审通过的单一数字分数修正落到 xlsx / extra_sheets.json。"""
from __future__ import annotations

import json
import re
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "CPU-GPU-SoC_代际档位表_v2.xlsx"
CONFIG = ROOT / "data" / "extra_sheets.json"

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
SHEETS = {"专业显卡·NVIDIA", "专业显卡·AMD", "专业显卡·Intel", "服务器CPU·Intel", "服务器CPU·AMD"}


def tier_index(score: float) -> int:
    for i, limit in enumerate([1000, 2000, 4000, 8000, 16000, 32000]):
        if score < limit:
            return i
    return 6


def max_score(text: str):
    nums = [float(x.replace(",", "")) for x in re.findall(r"[~≈]?(\d[\d,]*)", text or "")]
    return max(nums) if nums else None


def main():
    decisions = []
    for f in sorted((ROOT / "data" / "verify" / "decisions").glob("*.json")):
        decisions += json.loads(f.read_text(encoding="utf-8")).get("decisions", [])

    fixes = {}
    for d in decisions:
        if d.get("decision") != "apply" or d.get("field") != "score":
            continue
        c = str(d.get("corrected", "")).replace(" ", "")
        if not re.fullmatch(r"~?\d[\d,]*", c):
            continue
        value = int(c.replace("~", "").replace(",", ""))
        fixes[(d["sheet"], d["name"])] = value

    # 服务器 AMD 代际修正
    arch_fix = {("服务器CPU·AMD", "EPYC 9335"): "EPYC Turin (Zen 5)",
                ("服务器CPU·AMD", "EPYC 9375F"): "EPYC Turin (Zen 5)"}

    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    cfg_sheets = {s["name"]: s for s in cfg["sheets"]}
    cfg_applied = 0
    for (sheet, name), value in fixes.items():
        if sheet not in SHEETS:
            continue
        obj = cfg_sheets[sheet]
        for m in obj["models"]:
            if m["model"] == name:
                m["score"] = value
                cfg_applied += 1
                break
        if (sheet, name) in arch_fix:
            for m in obj["models"]:
                if m["model"] == name:
                    m["arch"] = arch_fix[(sheet, name)]
    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    wb = openpyxl.load_workbook(XLSX)
    xlsx_applied = 0
    skipped = []
    by_sheet = {}
    for (sheet, name), value in fixes.items():
        by_sheet.setdefault(sheet, []).append((name, value))

    for sheet, items in by_sheet.items():
        if sheet in SHEETS or sheet not in wb.sheetnames:
            continue
        ws = wb[sheet]
        todo = {n.lower(): v for n, v in items}
        for row in ws.iter_rows():
            for cell in row:
                text = cell.value
                if not isinstance(text, str) or "\n" not in text:
                    continue
                lines = text.split("\n")
                changed = False
                for i, line in enumerate(lines[:-1]):
                    key = line.strip().lower()
                    if key not in todo:
                        continue
                    nxt = lines[i + 1].strip()
                    if re.fullmatch(r"~?\d[\d,]*", nxt):
                        new = ("~" if nxt.startswith("~") else "") + str(todo.pop(key))
                        lines[i + 1] = new
                        changed = True
                if changed:
                    cell.value = "\n".join(lines)
                    score = max_score(cell.value)
                    color = TIERS[tier_index(score)][1] if score is not None else "FFF2F7F4"
                    cell.fill = PatternFill("solid", fgColor=color)
                    cell.font = Font(name=cell.font.name, size=cell.font.sz, bold=cell.font.bold,
                                     color="FFFFFFFF" if color in LIGHT_TEXT else "FF2A3546")
                    xlsx_applied += 1
        for n in todo:
            skipped.append((sheet, n))
    wb.save(XLSX)

    print("fixes", len(fixes), "config", cfg_applied, "xlsx cells", xlsx_applied, "skipped", len(skipped))
    for s in skipped[:20]:
        print("skip", s)


if __name__ == "__main__":
    main()
