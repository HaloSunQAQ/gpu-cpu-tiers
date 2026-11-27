# -*- coding: utf-8 -*-
"""Split the v1 combined tables (gen/table_*.json) into per-vendor v2 sheets.

Source of truth for scores stays identical to v1 (Time Spy / Cinebench R23);
only the layout changes: one company per sheet, columns = that company's tiers.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(ROOT, "..", "gpu-cpu-tiers", "gen")
OUT = os.path.join(ROOT, "gen_v2")

GPU_TITLES = {
    "desktop": "桌面 GPU · 代际 × 档位",
    "mobile": "移动（笔记本）GPU · 代际 × 档位",
}
BENCH = {"gpu": "3DMark Time Spy", "cpu": "Cinebench R23 多核"}


def load(tid):
    p = os.path.join(GEN, f"table_{tid}.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


YEAR_RE = re.compile(r"^(\d{4}(?:–\d{4})?|—)\s*·?\s*")


AMD_RE = re.compile(r"(?<![A-Za-z])(Athlon|Duron|Sempron|Phenom|Ryzen|Threadripper|EPYC|Opteron|"
                    r"FX-?\d|FX\b|Bulldozer|Vishera|Richland|Trinity|Llano|Kaveri|Zen|Piledriver|"
                    r"Steamroller|Excavator|Turion|K6|K7|K8|K10)")
INTEL_RE = re.compile(r"(Pentium|Celeron|Core\b|Xeon|Atom|Ultra\s*\d|Nehalem|Westmere|Sandy|Ivy\b|Haswell|"
                      r"Broadwell|Skylake|Kaby|Coffee|Comet|Rocket|Alder|Raptor|Meteor|Arrow|Panther|"
                      r"Lunar|Tiger|Ice Lake|Tremont|Gracemont|NetBurst|Prescott|Conroe|Kentsfield)")


def _brand_of(text):
    t = text or ""
    if AMD_RE.search(t):
        return 1
    if INTEL_RE.search(t):
        return 0
    return None


def _split_top(text):
    """Split on '/' only outside parentheses: 'Ultra 200 (Arrow/Lunar Lake)' stays whole."""
    out, buf, depth = [], "", 0
    for ch in text or "":
        if ch in "(（":
            depth += 1
        elif ch in ")）":
            depth = max(0, depth - 1)
        if ch == "/" and depth == 0:
            out.append(buf)
            buf = ""
            continue
        buf += ch
    out.append(buf)
    return [p.strip() for p in out if p.strip()]


def _sub_half(sub, side):
    """The same-vendor half of a sub line, minus vendor prefix; '' if it says 'none'."""
    if not sub:
        return ""
    half = sub.split("→", 1)[1] if "→" in sub and side == 1 else (sub.split("→", 1)[0] if "→" in sub else sub)
    half = half.strip()
    if re.search(r"无|没有|停在|未发布|同期无", half):
        return ""
    half = re.sub(r"^(AMD|Intel|NVIDIA)\s+", "", half)
    return half.strip()


def split_cpu(label, sub, side, vendor_name):
    """CPU rows: label='2000–2001 · Pentium III / Athlon', sub='Intel P6 … → AMD K7 …'.

    Label halves are not reliably Intel/AMD by position ('2008–2009 · Core i7 (Nehalem)'
    names only Intel, the AMD part lives in `sub`), so halves are classified by brand
    keyword and a missing half is recovered from the sub line.
    """
    year, rest = "", label
    m = YEAR_RE.match(label)
    if m:
        year = m.group(1).strip(" ·")
        rest = label[m.end():]
    parts = _split_top(rest)
    mine = [p for p in parts if _brand_of(p) == side]
    if mine:
        part = " / ".join(mine)
    elif parts:
        # label names only the rival vendor (or both are rival): borrow the sub's half
        part = _sub_half(sub, side)
    else:
        part = rest
    if year:
        new_label = f"{year} · {part}".strip(" ·") if part else f"{year} · 同期无对应新品"
    else:
        new_label = part.strip() or "同期无对应新品"
    new_sub = ""
    if sub and "→" in sub:
        a, b = sub.split("→", 1)
        new_sub = (a if side == 0 else b).strip()
    elif sub:
        new_sub = sub
    return new_label, new_sub


def split_gpu(label, sub, side, vendor_name):
    """GPU rows: label='GeForce FX (Rankine)', sub='2003 · Radeon 9000/9800 (R200/R300)'."""
    year = ""
    m = YEAR_RE.match(sub or "")
    if m:
        year = m.group(1).strip(" ·")
    if side == 0:  # NVIDIA: label is the arch, sub becomes the year
        return (label.strip(), year)
    # AMD: label becomes '<year> · <Radeon family>', sub becomes the arch code
    rest = sub or ""
    if m:
        rest = (sub or "")[m.end():]
    rest = rest.strip()
    arch = ""
    am = re.search(r"\(([^()]+)\)\s*$", rest)
    if am:
        arch = am.group(1).strip()
        rest = rest[:am.start()].strip()
    new_label = f"{year} · {rest}" if year else rest
    return (new_label or label.strip(), arch)


def vendor_table(src, vendor_name, sheet_name, title, subtitle, footnote, side, bands=None, domain="cpu"):
    rows = []
    for r in src["rows"]:
        cells = r["cells"].get(vendor_name, [])
        if not any(cells):
            continue
        if domain == "cpu":
            label, sub = split_cpu(r["label"], r.get("sub", ""), side, vendor_name)
        else:
            label, sub = split_gpu(r["label"], r.get("sub", ""), side, vendor_name)
        rows.append({"label": label, "sub": sub, "cells": {vendor_name: cells}})
    v = next(x for x in src["vendors"] if x["name"] == vendor_name)
    tbl = {"sheet_name": sheet_name, "title": title, "subtitle": subtitle, "footnote": footnote,
           "vendors": [{"name": vendor_name, "cols": v["cols"]}], "rows": rows}
    if bands:
        tbl["bands"] = bands
    return tbl


def main():
    os.makedirs(OUT, exist_ok=True)
    out = {}

    gd = load("gpu_desktop")
    gm = load("gpu_mobile")
    cd = load("cpu_desktop")
    cl = load("cpu_laptop")

    out["gpu_desktop_nvidia"] = vendor_table(
        gd, "NVIDIA", "桌面GPU·NVIDIA", "桌面 GPU · NVIDIA · 代际 × 档位",
        "3DMark Time Spy · 2002–2026", FOOT_GPU, 0, domain="gpu")
    out["gpu_desktop_amd"] = vendor_table(
        gd, "AMD", "桌面GPU·AMD", "桌面 GPU · AMD · 代际 × 档位",
        "3DMark Time Spy · 2002–2026", FOOT_GPU, 1, domain="gpu")
    out["gpu_mobile_nvidia"] = vendor_table(
        gm, "NVIDIA", "移动GPU·NVIDIA", "移动 GPU · NVIDIA · 代际 × 档位",
        "3DMark Time Spy · 笔记本独显 · 2008–2026", FOOT_GPU_M, 0, domain="gpu")
    out["gpu_mobile_amd"] = vendor_table(
        gm, "AMD", "移动GPU·AMD", "移动 GPU · AMD · 代际 × 档位",
        "3DMark Time Spy · 笔记本独显 · 2008–2026", FOOT_GPU_M, 1, domain="gpu")
    out["cpu_desktop_intel"] = vendor_table(
        cd, "Intel", "桌面CPU·Intel", "桌面 CPU · Intel · 代际 × 档位",
        "Cinebench R23 多核 · 消费级 · 2000–2026", FOOT_CPU, 0)
    out["cpu_desktop_amd"] = vendor_table(
        cd, "AMD", "桌面CPU·AMD", "桌面 CPU · AMD · 代际 × 档位",
        "Cinebench R23 多核 · 消费级 · 2000–2026", FOOT_CPU, 1)
    out["cpu_desktop_egg"] = vendor_table(
        cd, "彩蛋", "桌面CPU·特邀嘉宾", "桌面 CPU · 特邀嘉宾",
        "Cinebench R23 · Xeon / EPYC", FOOT_EGG, 0)
    out["cpu_laptop_intel"] = vendor_table(
        cl, "Intel", "移动CPU·Intel", "移动 CPU · Intel · 代际 × 档位",
        "Cinebench R23 多核 · 笔记本处理器 · 2001–2026", FOOT_CPU_M, 0)
    out["cpu_laptop_amd"] = vendor_table(
        cl, "AMD", "移动CPU·AMD", "移动 CPU · AMD · 代际 × 档位",
        "Cinebench R23 多核 · 笔记本处理器 · 2001–2026", FOOT_CPU_M, 1)

    for k, t in out.items():
        with open(os.path.join(OUT, f"{k}.json"), "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False, indent=1)
        n = sum(1 for r in t["rows"])
        print(f"{k:22s} rows={n:2d} cols={len(t['vendors'][0]['cols'])}")


FOOT_GPU = ("布局：一张表只放一家（NVIDIA / AMD 分开），行=架构代际，列=该代产品档位；SUPER / Ti / XT / GRE 等刷新波次并入家族单元格，不单独占行。\n"
            "跑分口径：3DMark Time Spy Graphics。2003–2012 段为按频率/流处理器/理论算力拟合的硬估算（带 ~，误差约 ±30%~±80%），2013 年起为站点实测/基准分。\n"
            "着色：全表统一的绝对色标（<1000 / 2000 / 4000 / 8000 / 16000 / 32000，二倍递增，深蓝=低、深红=高），格内取家族最高分；所以本表最强格不一定是红色。列自左向右由强到弱、行自上而下由新到旧（左上角=最新+最强）。同格最多列 3 个家族，由弱到强排列。")
FOOT_GPU_M = ("布局：一张表只放一家；行=架构代际，列=笔记本独显档位。跑分口径 3DMark Time Spy Graphics；早期为估算（带 ~）。\n"
              "同格最多 3 个家族，由弱到强；着色分档与桌面表一致。")
FOOT_CPU = ("布局：一张表只放一家（Intel / AMD 分开），行=代际，列=产品档位；对面厂商同代架构不再并排。\n"
            "跑分口径：Cinebench R23 多核。2000–2013 段为按核心数/频率拟合的硬估算（带 ~）。着色为全表统一绝对色标 1000 / 2000 / 4000 / 8000 / 16000 / 32000；列自左向右由强到弱、行由新到旧。\n"
            "同格最多 3 个家族，按家族内最高分排序（v2 修正 v1 的排序键错位），后缀以 / 并列、分数顺序对应。")
FOOT_EGG = ("特邀嘉宾：Xeon E3 / E5、Opteron、EPYC 等服务器/二手洋垃圾，跑分同为 Cinebench R23 多核，与消费级同尺子可直接比较。\n"
            "每格最多 2 个家族；带 ~ 为估算。")
FOOT_CPU_M = ("布局：一张表只放一家；行=代际（2001 Pentium III-M 起），列=笔记本 CPU 档位。跑分口径 Cinebench R23 多核，2001–2014 段为估算（带 ~）。\n"
              "同格最多 3 个家族，按家族内最高分排序；着色分档与桌面 CPU 表一致。")

if __name__ == "__main__":
    main()
