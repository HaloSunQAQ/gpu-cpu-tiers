# -*- coding: utf-8 -*-
"""v2 core: shared model + xlsx writer for the 代际档位表 rebuild (per-vendor sheets)."""
import os, re, math, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------- colour scale
BANDS = [(0, 1000, "1976D2", "FFFFFF", "<1000"), (1000, 2000, "4FC3F7", "10212E", "1000–2000"),
         (2000, 4000, "4DB6AC", "10212E", "2000–4000"), (4000, 8000, "9CCC65", "10212E", "4000–8000"),
         (8000, 16000, "FDD835", "10212E", "8000–16000"), (16000, 32000, "EF6C00", "FFFFFF", "16000–32000"),
         (32000, 10 ** 9, "C62828", "FFFFFF", "≥32000")]
# mobile SoC scale (Geekbench 6 multi: 300 … 16000)
BANDS_SOC = [(0, 500, "1976D2", "FFFFFF", "<500"), (500, 1000, "4FC3F7", "10212E", "500–1000"),
             (1000, 2000, "4DB6AC", "10212E", "1000–2000"), (2000, 4000, "9CCC65", "10212E", "2000–4000"),
             (4000, 8000, "FDD835", "10212E", "4000–8000"), (8000, 12000, "EF6C00", "FFFFFF", "8000–12000"),
             (12000, 10 ** 9, "C62828", "FFFFFF", "≥12000")]
EMPTY = "E7F1EA"
DARK = "141B2B"
BRAND = {
    "NVIDIA": "5E8F00", "AMD": "C0202B", "Intel": "0A6CBF", "彩蛋": "B45309",
    "摩尔线程": "7A1FA2", "景嘉微": "6D4C41", "国产其他": "8E24AA",
    "Apple": "3A3A3A", "高通": "B71C1C", "联发科": "1565C0", "华为": "37474F",
    "三星": "1B5E20", "谷歌": "455A64", "紫光展锐": "00695C", "其他": "616161",
    "游戏机": "263238",
}
thin = Side(style="thin", color="FFFFFF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def band(score, bands=None):
    bands = bands or BANDS
    if score is None:
        return EMPTY, "10212E"
    for lo, hi, bg, fg, _ in bands:
        if lo <= score < hi:
            return bg, fg
    return bands[-1][2], bands[-1][3]


# ---------------------------------------------------------------- name helpers
PREFIXES = ["NVIDIA ", "AMD ", "ATI ", "Intel ", "Apple ", "Qualcomm ", "Qualcomm Technologies ",
            "MediaTek ", "Samsung ", "Google ", "UNISOC ", "HiSilicon "]


def short_name(name):
    n = (name or "").strip()
    for p in PREFIXES:
        if n.startswith(p):
            n = n[len(p):]
            break
    n = re.sub(r"^Xeon\s+", "", n)
    n = re.sub(r"^GeForce\s+", "", n)
    n = re.sub(r"^Radeon\s+", "", n)
    n = re.sub(r"^(Snapdragon|Dimensity|Kirin|Exynos|Tensor|Xring|Unisoc)\s+", lambda m: m.group(1) + " ", n)
    m = re.match(r"Core (i[3579])[- ](\w+)", n)
    if m:
        n = f"{m.group(1)}-{m.group(2)}"
    m = re.match(r"Core (Ultra\s*[3579])\s+(\w+)", n)
    if m:
        n = f"Ultra {m.group(1)[-1]} {m.group(2)}"
    m = re.match(r"Ryzen\s+(?:AI\s+)?(?:Max\+?\s+)?([3579])\s+(HX3D|HX)\s+(\w+)", n)
    if m:
        n = f"R{m.group(1)} {m.group(2)} {m.group(3)}"
    else:
        m = re.match(r"Ryzen\s+(?:AI\s+)?(?:Max\+?\s+)?([3579])\s+(\w+)", n)
        if m:
            n = f"R{m.group(1)} {m.group(2)}"
    m = re.match(r"Core (Ultra\s*X[3579])\s+(\w+)", n)
    if m:
        n = f"{m.group(1)} {m.group(2)}".replace("Core ", "")
    if re.search(r"\bPlus\b", name) and not n.endswith("+"):
        n = re.sub(r"\s*\bPlus\b", "+", n)
    n = re.sub(r"\s+", " ", n)
    return n


def fam_max(fam):
    sc = [v.get("score") for v in (fam.get("variants") or []) if v.get("score") is not None]
    if sc:
        return max(sc)
    return fam.get("color_score")


def _join_names(names):
    """Elide letter-only suffixes behind the first (standard) SKU name.

    'i9-12900H' + 'i9-12900HK' + 'i9-12900HX' → 'i9-12900H/K/X'.
    Only letter suffixes are elided: 'Core i7-13700K' + 'Core i7-13790F' keeps
    both names, because '90F' would be unreadable on its own. Long variant lists
    used to wrap to 5+ lines per cell and overflow the row height.
    """
    names = [n for n in names if n]
    if len(names) < 2:
        return "".join(names)
    base, out = names[0], [names[0]]
    for n in names[1:]:
        pre = os.path.commonprefix([base, n])
        while pre and pre[-1] in " -/":
            pre = pre[:-1]
        tail = n[len(pre):].strip()
        if len(pre) >= 3 and tail and not tail[0].isdigit():
            out.append(tail)
        else:
            out.append(n)
    return "/".join(out)


def fam_text(fam):
    """(name_line, score_line): standard SKU first, then other variants weak→strong."""
    variants = fam.get("variants") or []
    base = None
    for v in variants:
        if not (v.get("suffix") or "").strip():
            base = v
            break
    by_score = sorted(variants, key=lambda v: (v.get("score") if v.get("score") is not None else 0))
    ordered = ([base] + [v for v in by_score if v is not base]) if base else by_score
    parts, scores = [], []
    for v in ordered:
        parts.append(short_name(v.get("name", "")))
        if v.get("score") is not None:
            scores.append(("~" if v.get("est") else "") + f"{int(round(v['score']))}")
    if not parts:
        parts = [short_name(fam.get("family", ""))]
    return (_join_names(parts).replace("/", "/\u200b"),
            "/".join(scores).replace("/", "/\u200b"))


def _vis_units(s):
    """Display width in half-width units (CJK counts 2)."""
    return sum(2 if ord(ch) > 127 else 1 for ch in (s or ""))


def _wrap_lines(s, cap=22):
    """Rough number of wrapped lines for an 8pt cell of ~15-column width."""
    return max(1, math.ceil(_vis_units(s) / cap))


def _col_lines(s, width, pt_scale=1.05):
    """Wrapped-line estimate for a flat-table cell given its column width."""
    w = max(4, int((width or 12) * pt_scale))
    return max(1, math.ceil(_vis_units(s) / w))



# ---------------------------------------------------------------- table writer
def compress_bands(scores, bands, slots):
    """Legend for a table: only the bands actually used, merged to fit `slots` cells."""
    used = sorted({i for s in scores for i, b in enumerate(bands) if b[0] <= s < b[1]})
    if not used:
        return bands[:1]
    if len(used) <= slots:
        return [bands[i] for i in used]
    base, rem = divmod(len(used), slots)
    groups, i = [], 0
    for g in range(slots):
        n = base + (1 if g < rem else 0)
        groups.append(used[i:i + n])
        i += n
    out = []
    for g in groups:
        lo, hi = bands[g[0]][0], bands[g[-1]][1]
        bg, fg = bands[g[-1]][2], bands[g[-1]][3]
        label = bands[g[0]][4] if len(g) == 1 else f"{lo}–{hi if hi < 32000 else '32000+'}"
        out.append((lo, hi, bg, fg, label))
    return out


def _title_text(tbl):
    t = str(tbl.get("title", "")).strip()
    s = str(tbl.get("subtitle", "")).strip()
    # "· 代际 × 档位" is redundant on every sheet — dropping it lets one 14 pt
    # title size fit all 16 tables instead of each shrinking differently.
    t = t.replace(" · 代际 × 档位", "").replace(" · 代际档位", "")
    body = (t + "　　" + s) if s else t
    # a leading pad keeps the text clear of the renderer's top-left artefact
    return "　　" + body


def _title_font_size(tbl, ncols, widths=None, flat=False):
    """Shrink the 14 pt title when the sheet is too narrow to hold it."""
    txt = _title_text(tbl)
    if widths:
        avail = float(sum(widths))
    else:
        avail = 26 + (ncols - 1) * 15.0        # Excel column-width units
    need = _vis_units(txt) * 1.35               # ~pt → width-unit factor for 14 pt
    if need <= avail:
        return 14
    return max(9, round(14 * avail / need, 1))


def write_table(ws, tbl):
    vendors = tbl["vendors"]
    rows = tbl["rows"]
    bands = tbl.get("bands") or BANDS
    note = (tbl.get("footnote") or "").strip()
    ncols = 1 + sum(len(v["cols"]) for v in vendors)

    # title
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=_title_text(tbl))
    c.font = Font(bold=True, size=_title_font_size(tbl, ncols), color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK)
    c.alignment = Alignment(vertical="center", horizontal="left")
    ws.row_dimensions[1].height = 34

    # band legend: ALWAYS the full absolute scale, identical on every sheet, wrapped
    # into as many legend rows as the table is wide (rows 2..), so a colour means the
    # same number everywhere and nothing spills outside the table.
    slots = max(1, ncols - 1)
    nrows = max(1, -(-len(bands) // slots))
    per = -(-len(bands) // nrows)
    chunks = [bands[i:i + per] for i in range(0, len(bands), per)]
    ws.cell(row=2, column=1, value="跑分档位（全表统一）→").font = Font(bold=True, size=10, color="44506A")
    for ri, chunk in enumerate(chunks):
        lr = 2 + ri
        for ci, (lo, hi, bg, fg, label) in enumerate(chunk, start=2):
            cc = ws.cell(row=lr, column=ci, value=label)
            cc.fill = PatternFill("solid", fgColor=bg)
            cc.font = Font(bold=True, size=10, color=fg)
            cc.alignment = Alignment(horizontal="center", vertical="center")
            cc.border = BORDER
        ws.row_dimensions[lr].height = 20
    legend_rows = len(chunks)
    hdr = 2 + legend_rows          # group header row
    hdr2 = hdr + 1                 # column header row
    data0 = hdr2 + 1               # first data row
    last_row = data0 + len(rows) - 1

    # group + column headers
    hc = ws.cell(row=hdr, column=1, value=tbl.get("axis_label", "代际 / 架构"))
    hc.fill = PatternFill("solid", fgColor=DARK)
    hc.font = Font(bold=True, size=10, color="FFFFFF")
    hc.alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells(start_row=hdr, start_column=1, end_row=hdr2, end_column=1)

    col = 2
    for v in vendors:
        n = len(v["cols"])
        if n > 1:
            ws.merge_cells(start_row=hdr, start_column=col, end_row=hdr, end_column=col + n - 1)
        vc = ws.cell(row=hdr, column=col, value=v.get("title") or v["name"])
        vc.fill = PatternFill("solid", fgColor=BRAND.get(v["name"], "26314A"))
        vc.font = Font(bold=True, size=11, color="FFFFFF")
        vc.alignment = Alignment(horizontal="center", vertical="center")
        for i, label in enumerate(v["cols"]):
            rc = ws.cell(row=hdr2, column=col + i, value=label)
            rc.fill = PatternFill("solid", fgColor="E7ECF2")
            rc.font = Font(bold=True, size=9, color="2A3546")
            rc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        col += n
    ws.row_dimensions[hdr].height = 18
    ws.row_dimensions[hdr2].height = 26

    # data
    for ri, r in enumerate(rows):
        row = data0 + ri
        lc = ws.cell(row=row, column=1, value=r["label"] + (("\n" + r["sub"]) if r.get("sub") else ""))
        lc.fill = PatternFill("solid", fgColor="F7F9FA")
        lc.font = Font(bold=True, size=10, color="0F1722")
        lc.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        col = 2
        max_lines = 1
        for v in vendors:
            cols = r["cells"].get(v["name"], [])
            for ci in range(len(v["cols"])):
                fams = list(cols[ci]) if ci < len(cols) else []
                cell = ws.cell(row=row, column=col)
                if not fams:
                    cell.fill = PatternFill("solid", fgColor=EMPTY)
                else:
                    fams = sorted(fams, key=lambda f: fam_max(f) or 0)
                    bg, fg = band(max((fam_max(f) or f.get("color_score") or 0) for f in fams), bands)
                    lines = []
                    for f in fams:
                        nm, sc = fam_text(f)
                        lines.append((nm, sc))
                    cell.value = "\n".join(nm + ("\n" + sc if sc else "") for nm, sc in lines)
                    cell.fill = PatternFill("solid", fgColor=bg)
                    cell.font = Font(bold=True, size=8, color=fg)
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                    max_lines = max(max_lines, sum(_wrap_lines(nm, 17) + (1 if sc else 0) for nm, sc in lines))
                cell.border = BORDER
                col += 1
        ws.row_dimensions[row].height = min(220, max(30, 12 + 11.2 * max_lines))

    # footnote block
    if note:
        r0 = last_row + 2
        ws.merge_cells(start_row=r0, start_column=1, end_row=r0, end_column=ncols)
        fc = ws.cell(row=r0, column=1, value=note)
        fc.font = Font(size=9.5, color="3A4557")
        fc.alignment = Alignment(wrap_text=True, vertical="top")
        nlines = sum(max(1, math.ceil(len(ln) / max(20, (ncols - 1) * 6))) for ln in note.split("\n"))
        ws.row_dimensions[r0].height = min(220, 14 * nlines + 8)

    ws.column_dimensions["A"].width = tbl.get("col_a_width", 26)
    for i in range(2, ncols + 1):
        ws.column_dimensions[get_column_letter(i)].width = 15
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"


def write_notes(ws, rows, title="数据来源与规则"):
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 132
    t = ws.cell(row=1, column=1, value=title)
    t.font = Font(bold=True, size=15, color="FFFFFF")
    t.fill = PatternFill("solid", fgColor=DARK)
    ws.merge_cells("A1:B1")
    ws.row_dimensions[1].height = 30
    for i, (k, v) in enumerate(rows, start=3):
        a = ws.cell(row=i, column=1, value=k)
        a.font = Font(bold=True, size=10.5, color="101828")
        a.alignment = Alignment(vertical="top", wrap_text=True)
        b = ws.cell(row=i, column=2, value=v)
        b.font = Font(size=10.5, color="3A4557")
        b.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[i].height = min(150, 13.6 * max(1, math.ceil(len(v) / 64)) + 8)
    ws.sheet_view.showGridLines = False


def write_flat(ws, tbl):
    """Flat evidence table: one row per product (no 代际 × 档位 matrix)."""
    cols = tbl["cols"]
    rows = tbl["rows"]
    bands = tbl.get("bands") or BANDS
    ncols = len(cols)
    note = (tbl.get("footnote") or "").strip()

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=_title_text(tbl))
    c.font = Font(bold=True, size=_title_font_size(tbl, ncols,
                                                   widths=[c.get("width", 12) for c in cols]), color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK)
    c.alignment = Alignment(vertical="center", horizontal="left")
    ws.row_dimensions[1].height = 34

    for i, col in enumerate(cols, start=1):
        h = ws.cell(row=2, column=i, value=col["label"])
        h.fill = PatternFill("solid", fgColor=BRAND.get(tbl.get("brand", ""), "26314A"))
        h.font = Font(bold=True, size=10, color="FFFFFF")
        h.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        h.border = BORDER
    ws.row_dimensions[2].height = 28

    band_i = None
    for i, col in enumerate(cols, start=1):
        if col.get("band"):
            band_i = i
    r = 3
    for row in rows:
        max_lines = 1
        for i, col in enumerate(cols, start=1):
            v = row.get(col["key"], "")
            cell = ws.cell(row=r, column=i, value=v)
            cell.font = Font(size=9.5, color="101828")
            cell.alignment = Alignment(vertical="center", wrap_text=True,
                                       horizontal="center" if col.get("center") else "left")
            cell.border = BORDER
            if i == band_i:
                txt = str(v).strip()
                if txt in ("", "—", "-"):
                    cell.fill = PatternFill("solid", fgColor=EMPTY)
                    cell.font = Font(size=9.5, color="8A94A6")
                else:
                    try:
                        score = float(txt.replace("~", "").replace("≈", "").replace(",", "").split("（")[0] or 0)
                    except ValueError:
                        score = 0
                    bg, fg = band(score, bands)
                    cell.fill = PatternFill("solid", fgColor=bg)
                    cell.font = Font(size=9.5, color=fg, bold=True)
            if col.get("width"):
                ws.column_dimensions[get_column_letter(i)].width = col["width"]
            max_lines = max(max_lines, _col_lines(str(v), col.get("width")))
        ws.row_dimensions[r].height = min(70, max(18, 13.2 * max_lines + 6))
        r += 1

    if note:
        ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=ncols)
        fc = ws.cell(row=r + 1, column=1, value=note)
        fc.font = Font(size=9.5, color="3A4557")
        fc.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r + 1].height = min(200, 14 * (len(note) // 70 + 1) + 8)

    if not tbl.get("keep_widths"):
        ws.column_dimensions["A"].width = 26
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"


def build_workbook(tables, out_path, note_rows, note_title="数据来源与规则"):
    wb = Workbook()
    wb.remove(wb.active)
    for t in tables:
        ws = wb.create_sheet(title=t["sheet_name"])
        if t.get("kind") == "flat":
            write_flat(ws, t)
        else:
            write_table(ws, t)
    wn = wb.create_sheet(title="说明")
    write_notes(wn, note_rows, note_title)
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                f = c.font
                if f is None:
                    continue
                c.font = Font(name="Times New Roman", size=f.sz, bold=f.b, italic=f.i,
                              color=f.color, underline=f.u)
    wb.save(out_path)
    return out_path
