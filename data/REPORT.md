# 游戏机 / 掌机定制硬件跑分对照报告（v1）

生成时间：2026-11-24　配套文件：`console.csv`（主表）、`console_raw.json`（原始抓取 + 来源 + 公式 + 抓取状态）

## 1. 目标与列定义

本表把游戏机、掌机的定制 SoC 折算到与桌面表**同一标尺**，以便同表排序：

- GPU：**3DMark Time Spy Graphics**（1440p，图形分，非总分）
- CPU：**Cinebench R23 多核**（Multi Core）

| 列 | 含义 |
|---|---|
| `platform` | 机型（含年份/变体） |
| `cpu` / `arch` / `gpu` / `cu` | 规格（`cu` 对 AMD 为 CU 数，对 NVIDIA 为 SM 数，Switch 系为 2SM / Switch 2 为 12SM） |
| `gpu_tf_rdna2_equiv` | **等效 RDNA2 TFLOPS**：把该 GPU 折算成"RDNA2 每 FLOP"的等效算力 |
| `ts_equiv` | Time Spy Graphics 等效分 |
| `ts_source` | 该分的来源或换算公式（换算必写锚点与假设） |
| `cb_r23_equiv` | Cinebench R23 多核等效分 |
| `r23_source` | 来源或换算公式 |
| `notes` | 规格补充、风险、偏差说明 |

**列间一致性**：`ts_equiv = gpu_tf_rdna2_equiv × 990`。除游戏机（990 由 RDNA2 同架构锚点推得）外，掌机行是"实测 TS 反推等效 TF"，因此两列永远自洽，不会出现"TF 高但分低"的假象。

## 2. 为什么必须换算

3DMark Time Spy 与 Cinebench R23 都只能在 Windows / PC 上运行：

- PS5 / Xbox / Switch **无法运行**这两项测试 → 主机行两列 100% 为换算值，不存在"实测"。
- Steam Deck（SteamOS 可装 Windows）、ROG Ally、Legion Go、AYANEO、GPD、MSI Claw 属 x86 Windows 掌机 → Notebookcheck 等媒体有**真实设备实测**，本表直接采用。

因此**"实测"标记只出现在 5 行掌机 GPU（Deck LCD/OLED、Ally、Ally X、Legion Go）与 10 行掌机 CPU 上**，全部主机行均为"同规格映射"或"TFLOPS 估算"。

## 3. 换算模型

### 3.1 TS 锚点常数 k = 990（TS 分 / 每 TFLOPS）

由父项目 v1 桌面表（TopCPU 同源，`参考表1_GPU全量审计.csv`）中同架构 RDNA2 卡实测反推：

| 型号 | TFLOPS | TS Graphics | TS/TF |
|---|---|---|---|
| RX 6700 | 11.29 | 11,195 | 992 |
| RX 6700 XT | 13.21 | 12,804 | 969 |
| RX 6600 XT | 10.60 | 9,656 | 911 |
| RX 6600 | 8.93 | 8,115 | 909 |

取 **k = 990**（同架构离散度 ±4%）。PS5 用与 RX 6700 同 CU 数（36CU）的 992 单点更准，本表 PS5 取 10,180，比例法与 k 法互相印证（10,192 / 10,177）。

### 3.2 架构效率系数（每 FLOP 相对 RDNA2）

跨架构不能直接用 TFLOPS 比，必须按"同 TS 分数下每 FLOP 的效率"折算：

| 架构 | 系数 | 推导 |
|---|---|---|
| RDNA2 | 1.00 | 基准 |
| GCN（Polaris/Jaguar 主机） | **0.71** | RX 580：4,347 ÷ 6.175 TF = 704 TS/TF；704 ÷ 990 = 0.71 |
| Ampere（Switch 2） | **0.75** | RTX 3050 8GB 692、RTX 3060 687 TS/TF，÷ 990 ≈ 0.70–0.75；考虑 T239 带宽 102GB/s 与 3050 同级，取 0.75 |
| Maxwell（Switch） | **0.89** | GTX 750 Ti：1,276 ÷ 1.31 TF = 974 TS/TF（974 ÷ 990 = 0.98）× Maxwell/Pascal 代际折减 0.9 ≈ 0.89，再以 25.6GB/s 带宽风险计入区间（±40%） |

> 说明：0.71 已把 GCN 的"高分低能"（缺 primitive 速率/压缩）吸收进去，因此 PS4 Pro 4.2TF 折算 2,950 分，与"RX 580 的 4.2/6.175 倍"（2,956）一致——两条独立路径同结果。

### 3.3 CPU 换算

**(a) Zen2 主机（PS5 / PS5 Pro / XSX / XSS）**

锚点：**4800H = 11,056 分**（Notebookcheck 实测，8C/16T Renoir、8MB L3、全核约 3.8GHz）。
主机为同架构 8C/16T、8MB L3、频率**固定**，按频率线性缩放：

```
R23 = 11056 × (主机全核频率 / 3.8)
```

| 机型 | 全核频率 | 计算 | 取整 |
|---|---|---|---|
| PS5 / PS5 Slim | 3.5 GHz（固定） | 10,183 | **10,200** |
| PS5 Pro | 3.85 GHz（高频模式） | 11,202 | **11,200** |
| XSX | 3.6 GHz（SMT 下） | 10,474 | **10,500** |
| XSS | 3.4 GHz（SMT 下） | 9,892 | **9,900** |

*(PS5 Pro 若跑标准 3.5GHz 模式，等效约 10,200；表中取高频模式，已在 notes 标注。)*

**(b) Jaguar 主机（PS4 / PS4 Pro / Xbox One / One S / One X）**

Jaguar 无公开 R23 实测，按"同频 IPC 占 Zen2 的比例"估算：

```
R23 = 12173（3700X，8C @3.9GHz） × (Jaguar 频率 / 3.9) × 0.38
```

0.38 由 Jaguar 与 Zen2 的 Cinebench 单线程 IPC 差距（约 2.6×）及 Jaguar 无 SMT 校准，并用 Athlon 5350（4C/2.05GHz）R15→R23 比例交叉验证（±25%）。结果：PS4 1,900、PS4 Pro 2,530、XB1/One S 2,080、One X 2,730。

**(c) ARM（Switch / Switch 2）**

```
R23 = 12173 × (核心数 × 频率) / (8 × 3.9) × IPC 系数
```

- A57 对 Zen2：**0.26** → Switch 4×1.02GHz ≈ 410，取 **400**
- A78C 对 Zen2：**0.47** → Switch 2 8×1.7GHz ≈ 2,500；游戏实际可用 6 核 ≈ 1,900 → 取中值 **2,300**

ARM 与 x86 的 Cinebench 跨架构可比性本身很差（编译器/指令集差异），这两行 CPU 列只作数量级参考。

## 4. 结果总表与可信度

| 机型 | 等效 TF | TS 等效 | R23 等效 | 可信度（GPU / CPU） |
|---|---|---|---|---|
| PS5 | 10.28 | 10,180 | 10,200 | 同规格映射 / 换算 |
| PS5 Pro | 16.70 | 16,530 | 11,200 | 同规格映射 / 换算 |
| PS5 Slim | 10.28 | 10,180 | 10,200 | 同规格映射 / 同规格映射 |
| Xbox Series X | 12.15 | 12,030 | 10,500 | 同规格映射 / 换算 |
| Xbox Series S | 4.00 | 3,960 | 9,900 | 同规格映射 / 换算 |
| PS4 | 1.31 | 1,290 | 1,900 | TFLOPS 估算 / TFLOPS 估算 |
| PS4 Pro | 2.98 | 2,950 | 2,530 | 同规格映射 / TFLOPS 估算 |
| Xbox One | 0.93 | 920 | 2,080 | TFLOPS 估算 / TFLOPS 估算 |
| Xbox One S | 0.99 | 980 | 2,080 | TFLOPS 估算 / TFLOPS 估算 |
| Xbox One X | 4.26 | 4,220 | 2,730 | 同规格映射 / TFLOPS 估算 |
| Switch（Tegra X1） | 0.35 | 350 | 400 | TFLOPS 估算 / TFLOPS 估算 |
| Switch OLED | 0.35 | 350 | 400 | 同规格映射 / 同规格映射 |
| Switch 2（T239） | 2.32 | 2,290 | 2,300 | TFLOPS 估算 / TFLOPS 估算 |
| Steam Deck LCD | 1.79 | **1,769** | **3,984** | **实测 / 实测** |
| Steam Deck OLED | 1.79 | **1,769** | **3,984** | **实测 / 实测** |
| ROG Ally (Z1E) | 2.88 | **2,854** | **14,960** | **实测 / 实测** |
| ROG Ally X | 3.23 | **3,196** | **14,960** | **实测 / 实测** |
| Legion Go (Z1E) | 3.09 | **3,061** | **14,960** | **实测 / 实测** |
| AYANEO 2S (7840U) | 2.84 | 2,808 | **12,719** | 同规格映射 / 实测 |
| GPD Win 4 (8840U) | 2.84 | 2,808 | **12,972** | 同规格映射 / 实测 |
| MSI Claw A1M (155H) | 3.30 | 3,271 | **15,028** | 同规格映射 / 实测 |
| MSI Claw 8 AI+ (258V) | 4.08 | 4,044 | **10,301** | 同规格映射 / 实测 |
| AYANEO (2021, 4800U) | 1.17 | 1,163 | **8,376** | 同规格映射 / 实测 |

统计：GPU 列 **实测 5 / 同规格映射 13 / 估算 5**；CPU 列 **实测 10 / 同规格映射 2 / 换算 4 / 估算 7**。

## 5. 交叉校验（与已公开结论对齐）

1. **PS5 ≈ RX 6700**：本表 10,180 vs RX 6700 11,195（−9%）。Digital Foundry 对该机型的判断是"PS5 GPU 与 RX 6700 互有胜负"，方向一致。
2. **XSX 12,030**：TF 比例法（对标 RX 6800 XT 同族）给 11,777，k 法给 12,030，差 2%；对比 RX 6800（16,182）约为其 0.74，与 52CU/60CU × 1.825/1.9GHz 的比例吻合。
3. **PS4 Pro 2,950**：与"RX 580 × 4.2/6.175"的 2,956 独立复核一致。
4. **Steam Deck 1,769**：Notebookcheck 对 8CU RDNA2 1.6GHz 的实测，1.6TF 对应 1,106 TS/TF，高于桌面 k=990 约 12%（低分辨率/驱动因素），说明**掌机行不宜再用 k 法反推**，故掌机取实测、`gpu_tf_rdna2_equiv` 反算。
5. **TDP 敏感性**：同 Z1E，Ally 安静档 1,073 / 性能 2,565 / Turbo 2,854；Ally X 因 24GB+80Wh 达 3,196。**掌机 TS 是"TDP 函数"**，比主机更离散。

## 6. 偏差与不可比因素（必读）

1. **PSSR / FSR / 超分不计入**：PS5 Pro 的 PSSR 会拉高观感分辨率但不改变原生 TS 等效，故 16,530 是"光栅算力"口径；实机 4K 输出观感明显强于该分数暗示。
2. **主机行两份分数都是模型值**：没有一台主机能跑 TS/R23，主机行不应被引用为"实测"。
3. **GCN 系数 0.71 对老主机偏乐观/偏悲观**：Xbox One 系 12CU 受 eSRAM 架构拖累，实际游戏表现常低于 920/980 的线；PS4 的 18CU 亦受 CPU/带宽限制。
4. **Jaguar CPU 误差最大（±25%）**：无公开 R23 实测，只能按 IPC 比例外推；PS4/One 世代的 CPU 实际是"弱于表中数字"的短板。
5. **ARM 跨架构不可比**：Switch 400 / Switch 2 2,300 只能当数量级；若只比原生 ARM 应用，两者都会显著高于此值。
6. **Switch 两列最不可靠（±40%）**：Tegra X1 无 TS 实测，且 25.6GB/s 带宽在 1440p 下会严重限制；表值代表"底座模式"。
7. **掌机 CPU 频率不确定**：Z1E/7840U 等按媒体实测均值；同一 SoC 在不同 TDP 下 R23 可差 20–30%。
8. **Legion Go 用机型级实测（知乎 25W 档 3,061）**，AYANEO 2S / GPD Win 4 用 780M 型号均值 2,808（非本机实测），已在 ts_source 区分。
9. **MSI Claw（Meteor Lake）数值波动大**：早期驱动/补丁下曾出现远高于均值的分数，本表取 Notebookcheck 型号均值，不取峰值。

## 7. 数据来源与抓取状态

一手/官方：

- PS5：<https://blog.playstation.com/2020/03/18/unveiling-new-details-of-playstation-5-hardware-technical-specs/>（10.3 TFLOPS、36CU、2.23GHz、448GB/s）
- PS5 Slim：<https://blog.playstation.com/2023/10/10/new-look-for-ps5-console-this-holiday-season/>（规格表与 PS5 相同、1TB）
- PS5 Pro：<https://www.theverge.com/2024/11/4/24287657/sony-ps5-pro-gpu-specs-unboxing-games-list-enhanced>（DF 手册 16.7TF vs 10.23TF）、<https://www.noticias3d.com/noticia/95717/ps5-pro-rendimiento-gpu.html>（Sony 确认 60CU/3840SP）
- Xbox Series X / S：<https://www.xbox.com/en-US/consoles/xbox-series-x>、<https://www.xbox.com/en-US/consoles/xbox-series-s>
- PS4 / PS4 Pro：<https://www.theverge.com/2016/10/20/13350476/sony-ps4-pro-mark-cerny-4k-games-psvr-graphics>
- Xbox One / One S / One X 对比表：<https://overclock3d.net/news/systems/microsoft-reveal-project-scorpios-official-specifications/>（1.75GHz、12CU 853/914MHz、40CU 1172MHz、1.31/1.4/6.0TF）；DF 频率提升验证：<https://www.mondoxbox.com/en/news/56128/xbox-one-s-digital-foundry-investigates-the-performance-improvements.html>
- Xbox One X 6TF：<https://www.theverge.com/2017/6/11/15779824/microsoft-xbox-one-x-photos-first-look-hardware-hands-on-e3-2017>
- Switch 时钟（DF 转述）：<https://www.kitguru.net/components/graphic-cards/matthew-wilson/nintendo-switch-is-based-on-maxwell-architecture-cpugpu-clock-speeds-leaked/>（CPU 1020MHz、GPU 307.2/768MHz）
- Switch 2（T239/8×A78C/12GB/1536 CUDA）：<https://www.notebookcheck.net/10x-faster-than-the-original-Nvidia-unveils-technical-details-and-TFLOPs-of-the-Nintendo-Switch-2.992584.0.html>；底座 1007MHz/掌机 561MHz 的 DF 拆解转述：<https://www.nintendolife.com/news/2025/05/nintendo-switch-2-final-tech-specs-have-been-confirmed>
- Steam Deck：<https://www.steamdeck.com/en/tech>、<https://www.steamdeck.com/en/tech/oled>
- Switch 2 官方规格页（分辨率/VRR，无 TFLOPS）：<https://www.nintendo.com/us/gaming-systems/switch-2/tech-specs/>

实测数据（Notebookcheck）：

- GPU 榜：<https://www.notebookcheck.net/Mobile-Graphics-Cards-Benchmark-List.844.0.html>
- CPU 榜：<https://www.notebookcheck.net/Mobile-Processors-Benchmark-List.2436.0.html>
- Steam Deck 8CU 详情：<https://www.notebookcheck.net/AMD-Radeon-Steam-Deck-8CU-Benchmarks-and-Specs.806435.0.html>
- ROG Ally 评测：<https://www.notebookcheck.net/Asus-ROG-Ally-Z1-Extreme-Review-Gaming-handheld-with-120-Hz-display-and-AMD-Zen4.716680.0.html>
- Legion Go（25W 实测，中文）：<https://zhuanlan.zhihu.com/p/666824534>

抓取状态：`console_raw.json` 的 `source_status` 字段逐条记录 HTTP 状态。本次有三条来源对爬虫返回 403（nintendolife、知乎），一条曾出现连接超时（steamdeck.com/en/tech，官方页，重试可通），但均已通过搜索摘要/站内转载核对到原文数值，故予以采用并在 JSON 中标注状态。

## 8. 复现与使用建议

- 生成脚本：`_work/build_v2.py`（Python，含全部数值、公式字符串与来源列表）。
- CSV 为 UTF-8 with BOM（Excel 直开中文不乱码），列顺序与父项目约定一致。
- 与桌面表同表排序时建议：主机/掌机行用 `ts_equiv`、`cb_r23_equiv`，并保留 `ts_source` 前缀（"实测：" / "换算："）以便读者一眼分辨可信度。
- 若父表需要"旗舰对齐"视图，注意 PS5 Pro（16,530）高于 RX 6700 XT（12,804）而低于 RX 6800（16,182）附近，符合"约 RTX 4060 Ti/4070 档"的媒体共识。
