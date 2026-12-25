# 2026-12-26 补漏审计报告

起因：用户问「R5 8400 在不在表里，再检查全不全」。

## 一、R5 8400 / 8400F

- **没有叫「Ryzen 5 8400」的型号**，只有 **Ryzen 5 8400F**（无核显，中国特供，2024-04 上市；Zen 4 Phoenix、6C/12T、4.2/4.7 GHz、6MB L2 + 16MB L3、65W、AM5、TSMC 4nm）。
- **Cinebench R23 多核 13,361**（单核 1,691），来源 <https://www.chipdb.cc/cpu/amd-ryzen-5-8400f>（CPU-DB / chipdb 聚合）。
  - 曾误看 Notebookcheck：它给 8400F 的「10331」其实是 **Geekbench 7 Multi-Core**，不是 R23（该页 R23 两栏对 8400F 为空）；已排除。
  - fpsbench 的 20,851 / 21,758 是错值，不采用。
- 同代同族一并补了：**R5 8600G 13,359**（单核 1,738）、**R5 8500G 11,521**（单核 1,794）。三款都在「桌面CPU·AMD」→「2022 · Zen 4」行 → R5 列（与已有的 R7 8700F/G、R3 8300G 同组）。

## 二、全不全？—— 审计方法

- 10 个子代理（其中 3 个因 429 限流重跑）分别对照外部目录/评测逐表查漏：桌面 CPU（Intel/AMD）、移动 CPU、桌面/移动 GPU（NVIDIA/AMD/Intel）、专业显卡、计算卡 + 服务器 CPU、手机 SoC、游戏机 + 国产 GPU。
- 内部一致性检查：无重复条目（跨表同名属正常：桌面/移动 RTX 5090、Apple A10 vs NVIDIA A10）、tier 与 best 一致、无空名、无负分。
- 结果：**确认不全**，共发现 100+ 条缺失候选，其中约 60 条有可核对的分数，已补；其余列在下方「仍未补」。

## 三、已补录（+67 条：1253 → 1320；有分 1208 → 1266；无分 45 → 54）

### 桌面 CPU · AMD（+14）
| 型号 | R23 多核 | 位置 |
|---|---:|---|
| R5 8400F | 13,361 | 2022 · Zen 4 / R5 |
| R5 8600G | 13,359 | 同上 |
| R5 8500G | 11,521 | 同上 |
| R7 7700X3D | 17,885 | 2022 · Zen 4 / R7（2026-07 上市） |
| R5 7500X3D | 12,414 | 2022 · Zen 4 / R5（2025-11 上市） |
| R3 3100 | 5,627 | 2019 · Zen 2 / R3 |
| R5 3500X | 6,717 | 2019 · Zen 2 / R5 |
| R5 3400G | 4,776 | 2018 · Zen+ / R5 |
| R3 3200G | 3,292 | 2018 · Zen+ / R3 |
| Athlon 3000G | 2,163 | 2018 · Zen+ / 入门 |
| R7 PRO 4750G | 12,693 | 2019 · Zen 2 / R7 |
| R7 PRO 4750GE | 9,995 | 同上 |
| R5 PRO 4650G | 9,173 | 2019 · Zen 2 / R5 |
| R3 PRO 4350G | 5,942 | 2019 · Zen 2 / R3 |

### 桌面 CPU · Intel（+13 条，3 个变体合并）
- 2022 Raptor Lake / 5 系：**i5-13400/F** 14,311
- 2024 Ultra 200S：**Ultra 5 225/F** 17,059/16,114；**Ultra 3 205** ~13,400（3 系，igor'sLAB）
- 2025–2026 Ultra 200S Plus / 入门：**Core 5 120** ~12,236
- 2013 Haswell：**i7-4770** ~4,415、**i7-4790** ~4,564、**i5-4590** ~3,167
- 2020 Comet Lake / 3 系：**i3-10100/F** 5,565
- 2012 Ivy Bridge：**i7-3770** ~3,650、**i5-3470** ~2,603
- 2011 Sandy Bridge：**i7-2600** ~3,289、**i5-2400** ~2,011
- 2017 Kaby Lake / 入门：**Pentium G4560** 2,160

### 移动 CPU（+16）
- Intel：Ultra X9 388H 17,663；Core 9 270H 18,000；Ultra 7 366H 18,290；Ultra 7 356H 18,187.5；Ultra 7 251HX 26,001；Core 5 220H 11,198；i7-13620H 15,176；i5-13420H 11,084；i7-10750H 7,463.5；i5-10300H 5,106
- AMD：R9 365 18,698；R9 HX 375 21,812；R9 465 17,462.5；Ryzen AI Max+ 388 18,759；R7 8840HX 25,265；R7 7735HS 13,106

### 显卡（+12）
- 桌面：RX 9050 8,866（RDNA 4 / 500·400）；GTX 1050 3GB 2,048（Pascal / 50）
- 移动：RTX 3050 6GB Laptop 4,696（Ampere / 50）；GTX 950M 971；GT 940M 377；Radeon 8050S (核显) 9,502
- 专业显卡：RTX A4500 12,815；RTX A5500 15,878；Quadro RTX 8000 13,586；RTX PRO 4500 Blackwell 19,760；Radeon PRO W7700 15,693；Radeon AI PRO R9700 28,325（新增 RDNA4 行）
- 计算卡（无 Time Spy，进「无 Time Spy 成绩」列）：B300（Blackwell Ultra）、H800、H20、L20、A100 SXM4 80GB、Tesla V100 32GB（~13,866 估算）、Instinct MI355X、Instinct MI350P、Gaudi 3（新 arch 行）、昇腾 950DT

### 服务器 CPU（+2）
- EPYC 9655P 121,254（StorageReview Dell R7715 单路实测）
- EPYC 9575F 111,149（StorageReview Turin 单路实测）

## 四、仍未补（按优先级）

1. **AMD 2026-12-11 新发 Ryzen 8000 refresh 13 款**：8695G / 8595G / 8495G / 8495GE / 8295GE / 8695F / 8395F 及 PRO 版（8695GE 等）。官方只是降 100MHz 的改款，**暂无公开 R23 实测**；桌面 CPU 表没有「无分」列，所以未收。待评测出来后补。
2. **HEDT / 工作站桌面 CPU 整条线缺失**：Intel X99/X299（i7-5820K/5960X/6950X、i9-7980XE/10980XE 等）、AMD Threadripper（1900X–7980X、PRO 5000WX/7000WX）。需要新增行或单独的表。
3. **移动 GPU 核显/MX 系列**：NVIDIA MX110–MX570 共 10 款、RTX 2050 之外 Turing 缺款、GTX 850M/860M/870M/880M/780M/770M/765M（Notebookcheck 无 Time Spy 中位数）；AMD 核显 890M 3,421 / 780M 2,808 / 880M 3,335 / 860M 2,565 / 680M 2,298 / 760M 2,281 / 660M 1,535 / 740M 1,527 / 840M 1,415 / 820M 808 / 8040S 4,033；Intel Meteor Lake Arc 8-core iGPU 3,271、Iris Xe G7 96EU 1,561。需要新增核显行/新列。
4. **2025–2026 掌机**：ROG Xbox Ally 1,769 / Ally X 3,620、Legion Go S 2,058、Legion Go 2 3,512、MSI Claw A8 3,331、Claw 8 EX AI+ 6,178、ONEXPLAYER X1 Pro 3,447、AYANEO 3 3,500、GPD Win 5 ~9,680、ROG Xbox Ally X20 3,689、Steam Deck OLED ~1,769。需要新增 2025/2026 行。
5. **国产 GPU**：芯动 风华3号、龙芯 LG200、兆芯 C-1190、龙芯 2K2000 核显（LG120）、景嘉微 JM7200、MTT S2000/S3000、砺算 LX 7G105、MTT S90（传闻）等，均无 Time Spy 成绩。
6. **手机 SoC 13 条估算候选**（GB6 多核 × 0.95，来源 cputronic 等聚合，未加）：天玑 9600、天玑 8250/7450X/7400X/7300X、Exynos 2700、M5 (iPad Pro)、M3 (iPad Air)、麒麟 9030 / 9050 / 9010S / T92A、展锐 T7250。部分值与已收型号倒挂，建议实测后再加。
7. **2026 新服务器 CPU（无 R23）**：AMD EPYC 9996（Venice, Zen 6, 256C）、Intel Xeon 6990E+（Clearwater Forest, 288C）、EPYC 9745/9555、Xeon 6787P。
8. **桌面 AMD 移动端 Ryzen 200 系列**：Ryzen 7 260 17,211.5、Ryzen 7 250 14,676、Ryzen 5 240 13,013 —— 需在「移动CPU·AMD」新增「2025 · Ryzen 200 系列」行。Ryzen AI Max+ 392 暂无可靠 R23。
9. **旧专业卡无可靠分**：Quadro P2200 / M6000 / M5000 / M2000 / K5200 / K5000 / K4200 / K4000、FirePro W6000 / W4300、Arc Pro B60 Dual 等，未收。
10. **此前校验遗留的 22 条结构修正**仍未落表（见 `data/verify/report.md`）。

## 五、口径备注

- 新增分数的来源：chipdb.cc（R23 多核聚合）、Notebookcheck 移动榜（R23 中位数 / Time Spy Graphics 中位数）、CPU-Monkey、StorageReview 单路实测、topcpu（专业卡 Time Spy Graphics）、Wccftech（7700X3D）、igor'sLAB（Ultra 3 205）。
- 带 `~` 的条目为估算或沿用旧表口径（如 Haswell/Ivy/Sandy 行原本全部带 `~`）；其余为来源数值。
- 部分新增为「家族合并」写法（`i5-13400/F`、`Ultra 5 225/F`、`i3-10100/F`），分隔符为 `/` + U+200B 零宽空格（生成器按此拆分变体，普通 `/` 不会被识别——本次踩过一次已修）。
- `scripts/add_cell_models.py` 可重复执行（按归一化型号名去重）；`scripts/build_extra_sheets.py` 重建 9 张 JSON 表；每次改完都要 `python scripts/build_site_data.py`。
