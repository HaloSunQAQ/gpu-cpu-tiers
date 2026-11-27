# -*- coding: utf-8 -*-
"""Assemble the v2 workbook: per-vendor sheets from gen_v2 + new domains (Intel/国产 GPU, SoC, consoles)."""
import json, os, sys, glob, datetime, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import v2_core as C

GEN2 = os.path.join(ROOT, "gen_v2")
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "CPU-GPU-SoC_代际档位表_v2.xlsx")

ORDER = ["gpu_desktop_nvidia", "gpu_desktop_amd", "gpu_desktop_intel", "gpu_desktop_cn",
         "gpu_mobile_nvidia", "gpu_mobile_amd", "gpu_mobile_intel",
         "cpu_desktop_intel", "cpu_desktop_amd",
         "cpu_desktop_egg", "cpu_laptop_intel", "cpu_laptop_amd", "soc", "soc_all", "console"]


def load_gen2():
    out = {}
    for p in glob.glob(os.path.join(GEN2, "*.json")):
        tid = os.path.basename(p)[:-5]
        with open(p, encoding="utf-8") as f:
            out[tid] = json.load(f)
    return out


# 统一坐标：行=上新下旧；列=左强右弱（左上角=最新最强）。
# AMD 的表在 v1 里是弱→强排的，这里翻过来对齐 NVIDIA / Intel。
WEAK_LEFT = (["入门", "R3", "R5", "R7", "R9"],
             ["500 · 400", "600", "700", "800", "900"],
             ["E3 至强", "E5 至强", "其他洋垃圾"])


def normalize_left_strong(tbl):
    if tbl.get("kind") == "flat" or not tbl.get("vendors"):
        return tbl
    v = tbl["vendors"][0]
    if v["cols"] in WEAK_LEFT:
        v["cols"] = list(reversed(v["cols"]))
        for r in tbl.get("rows", []):
            cells = r.get("cells", {}).get(v["name"])
            if cells:
                r["cells"][v["name"]] = list(reversed(cells))
        print("flipped cols ->", v["cols"])
    if v["cols"] and v["cols"][0] == "其他洋垃圾":
        v["cols"][0] = "其他（EPYC / X 系）"
    return tbl


def newest_on_top(tbl):
    """最新的一代放在最上面——翻完列序之后，左上角就是「最新 + 最强」。"""
    if tbl.get("kind") == "flat" or not tbl.get("vendors"):
        return tbl
    tbl["rows"] = list(reversed(tbl.get("rows", [])))
    print("newest on top ->", tbl.get("sheet_name"))
    return tbl


def notes_rows(meta):
    return [
        ("本表来历", "v2 重建版。v1 把各厂商混在 4 张表里（行 = 代际、列 = 档位、方格内并排 NVIDIA / AMD），"
                 "v2 按公司拆成独立工作表：NVIDIA、AMD、Intel、国产 GPU 各自一张，CPU 的 Intel / AMD 也各一张；"
                 "分数口径与 v1 一致，新增手机 SoC 与游戏机/掌机两个域。原表 CPU-GPU_代际档位表.xlsx 保持不动。"),
        ("工作表索引", "① 桌面GPU·NVIDIA ② 桌面GPU·AMD ③ 桌面GPU·Intel ④ 桌面GPU·国产 ⑤ 移动GPU·NVIDIA ⑥ 移动GPU·AMD "
                 "⑦ 移动GPU·Intel ⑧ 桌面CPU·Intel ⑨ 桌面CPU·AMD ⑩ 桌面CPU·特邀嘉宾（EPYC / Xeon 等） "
                 "⑪ 移动CPU·Intel ⑫ 移动CPU·AMD ⑬ 手机SoC·旗舰到入门 ⑭ 手机SoC·全量 ⑮ 游戏机·掌机 ⑯ 说明"),
        ("跑分口径", "桌面/移动 GPU = 3DMark Time Spy（Graphics 分优先）；桌面/移动 CPU = Cinebench R23 多核；"
                 "手机 SoC = Geekbench 6 多核实测 × 0.95 折算成「R23 多核等效」（M4 14987→13833、M1 8035→7782 等双基准样本标定），"
                 "这样手机和桌面 CPU 落在同一张绝对色标上；游戏机 / 掌机 = 同规格桌面硬件映射出来的 Time Spy / R23 等效分。"
                 "折算后的手机分数仍是量级对照，不是精确换算（±10%）。"),
        ("行（代际）", "从上到下 = 由新到旧（最新的一代在最上面，一眼就能看到）。GPU 按架构（NVIDIA：Tesla / Fermi / Kepler / Maxwell / Pascal / Turing / Ampere / Ada / Blackwell；"
                 "AMD：GCN / RDNA / CDNA；Intel：Alchemist / Battlemage / Xe-LPG / Xe2-LPG / Xe3；国产：JFM / MUSA / 景嘉微 JM 系）；"
                 "CPU 从 2000 年 Pentium III / Athlon 起每代一行；手机 SoC 按上市年份；游戏机按发售世代。"),
        ("列（档位）", "从左到右 = 由强到弱（左上角 = 最新 + 最强）。NVIDIA = TITAN·90/80/70/60/50/30·GT；AMD = 900/800/700/600/500·400；"
                 "Intel = 70 系 / 主流 / 入门 / 工作站 Pro；摩尔线程 = S8/S7/S6/S3；"
                 "CPU = Intel 9/7/5/3 系 + 入门、AMD R9/R7/R5/R3 + 入门；手机 SoC = 旗舰 / 次旗舰 / 中端 / 入门（按当年最高分相对切分）。"),
        ("家族合并", "同型号数字的变体合并进一格（RTX 4070 / SUPER / Ti SUPER，i9-14900K/KF/KS/F），格内以 / 分隔后缀、分数顺序一一对应；"
                 "消费级每格最多 3 个家族（特邀嘉宾 / 彩蛋区 2 个），按家族内最高分由弱到强排列"
                 "——这一条修掉了 v1 用「标准版分数」排序造成的 5 处顺序错位（如 i7-13700 排在 13790F 之前）。"),
        ("着色规则", "全表统一的绝对色标，不是每张表各自归一：1000 / 2000 / 4000 / 8000 / 16000 / 32000（二倍递增，深蓝→深红），"
                 "格内取家族最高分，表头图例固定画全部 7 档、每张表完全一致。所以「最强」不一定是红色，红也不代表「本表第一」——"
                 "红色只要求绝对分 ≥32000（GPU 单卡 Time Spy / CPU R23 同一把尺子），够不着就停在黄或橙，哪怕它是这张表里最强的。"),
        ("估算值", "带 ~ 前缀为估算：站点缺老硬件现代基准时，按频率 / 流处理器 / 理论算力用同代已知型号拟合外推；"
                 "游戏机、掌机、部分手机 SoC 的等效分也都带 ~。"),
        ("与 v1 的差异", "1) 4 张混排表 → 16 张按公司/平台拆分的表，每张只看一家厂商的纵向演进；"
                 "2) 新增 Intel 独显、国产 GPU（摩尔线程 / 景嘉微 / 砺算）、手机 SoC（271 颗，全量另表）、游戏机掌机（23 台）；"
                 "3) 修正 v1 的家族排序错位；4) 不再保留 v1 的「相对桌面旗舰 %」列——那列分母取非 K 标准版，"
                 "曾出现 117% 这种自相矛盾的值，且对判断强弱没有增量信息；"
                 "5) 坐标统一：原表 AMD 的 CPU/GPU 表是「弱→强」反着排的，v2 全部改成「行由新到旧、列由强到弱」，"
                 "任何一张表的左上角都是最新 + 最强；6) 色标统一：手机表原来自带一套 500–12000 的分档，"
                 "现在与 CPU/GPU 共用同一套绝对分档。"),
        ("已知短板", "手机 SoC 的 2014–2017 段偏弱（Geekbench 6 2019 年才发布，老芯片只有 GB5 / GFXBench 间接值，误差 ±20–30%）；"
                 "景嘉微 JM9/JM11 只有 DX11 驱动，跑不了 Time Spy，故只列型号不给分；"
                 "摩尔线程 S80 需要 PES 270.90+ alpha 驱动才有 DX12，分数偏低属驱动限制；"
                 "手机 SoC 的 R23 等效分由 GB6 × 0.95 折算（4 W 级功耗 vs 65 W+，只作量级对照，不能当跑分互比）；"
                 "「桌面GPU·Intel」的工作站 Pro 是独立产品线，不参与消费级档位的强弱排序，故排在最后一列。"),
        ("复核提示", "GPU / CPU 原始数据与 v1 同源（TopCPU.net 2026-11 快照，已核对源站无新增、无变分）；"
                 "Intel 独显 / 国产 GPU 来自 TopCPU + 官网 + 媒体实测；手机 SoC 来自极客湾 SOCPK + NanoReview；"
                 "游戏机来自 Digital Foundry / 各站实测换算。逐条来源见各表页脚与 data\\ 下的 CSV。"),
        ("生成时间", meta.get("generated", "")),
    ]


def main():
    tables = load_gen2()
    sel = [newest_on_top(normalize_left_strong(tables[k])) for k in ORDER if k in tables]
    missing = [k for k in ORDER if k not in tables]
    if missing:
        print("MISSING:", missing)
    meta = {"generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
    tmp = OUT.replace(".xlsx", ".tmp.xlsx")
    C.build_workbook(sel, tmp, notes_rows(meta))
    try:
        os.replace(tmp, OUT)
    except PermissionError:
        print("LOCKED: 关掉 WPS / Excel 后再跑；临时文件留在", tmp)
    print("XLSX", OUT, "sheets", len(sel) + 1)


if __name__ == "__main__":
    main()
