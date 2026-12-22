# 显卡 / CPU / SoC 代际档位表

把 2000 年至今的桌面 / 移动 CPU、2000 年至今的显卡，以及 2014 年至今的手机 SoC，按「**代际 × 档位**」整理成 29 张矩阵表，专业显卡与服务器 CPU 单独成表。

> **一张表只看一家厂商。** 行 = 代际，自上而下由新到旧；列 = 档位，自左向右由强到弱。所以每张表的左上角，永远是这家厂商「最新 + 最强」的那一颗。

![高通骁龙档位表预览](docs/preview-qualcomm.png)

<sub>上图由 `CPU-GPU-SoC_代际档位表_v2.xlsx` 的「手机SoC·高通」表渲染，年份自上而下递减、产品线自左向右从旗舰到入门。</sub>

## 在线查询 / npm

- **网页版**：<https://halosunqaq.github.io/gpu-cpu-tiers/> —— 输入 `i9-14900K`、`RTX 5070 Ti`、`骁龙 8 Elite`、`Switch 2`，直接看它属于第几档、相当于桌面什么水平，也能翻完 29 张原表。
- **多语言**：右上角可切换 English / 日本語 / 한국어 / 繁體中文；页面文字在浏览器里实时调用微软的免 key 翻译接口，失败时自动改用 Google 翻译；不预生成译文（两个接口都失效时按钮会提示并回到中文）。
- **npm 包**：<https://www.npmjs.com/package/gpu-cpu-tiers>（包名沿用 `gpu-cpu-tiers`，界面与文档统一写作「显卡」）
- **命令行**：

  ```bash
  npx gpu-cpu-tiers 14900K
  npx gpu-cpu-tiers "RTX 5070 Ti" --json
  ```

- **作为库**：

  ```js
  const { level, find } = require('gpu-cpu-tiers')

  level('骁龙 8 Elite')
  // → { score: 9732, tier: { label: '中高端' }, explanation: '≈ 桌面 R3 8300G 的水平…' }

  find('5070')   // 返回所有匹配条目
  ```

## 快速开始

- 查水平：打开上面的网页，或 `npx gpu-cpu-tiers <型号>`。
- 看表：双击 `CPU-GPU-SoC_代际档位表_v2.xlsx`（22 个工作表，底部标签切换厂商 / 平台）。
- 改表：在 `CPU-GPU-SoC_代际档位表_v2.univer` 里改，导出覆盖 xlsx，再跑 `python scripts/build_site_data.py` 重新生成网页与 npm 包的数据（**不要重跑 Python 流水线**，见「修改与复现」）。
- 查原始分：`data/soc.csv`（手机 SoC 300 条，含 Geekbench 6 / Wild Life Extreme 原始分）、`data/console.csv`、`data/gpu_intel_cn.csv`。

## 29 张数据表 + 说明

一张表 = 一家厂商（或一个平台）。

| # | 工作表 | 行 | 列 |
|---|---|---|---|
| 1 | 桌面显卡·NVIDIA | 架构代际 15 行 | TITAN·90 / 80 / 70 / 60 / 50 / 30·GT |
| 2 | 桌面显卡·AMD | 架构代际 14 行 | 900 / 800 / 700 / 600 / 500·400 |
| 3 | 桌面显卡·Intel | Alchemist / Battlemage | 旗舰 70 系 / 主流 50 系 / 入门 30 系 |
| 4 | 桌面显卡·国产 | 8 行（2026–2019 + 未公开） | 旗舰 ≥8000 / 主流 4000–8000 / 入门 <4000 / 无 Time Spy 成绩 |
| 5 | 专业显卡·NVIDIA | Quadro2 → Blackwell 12 行（2000–2026） | 旗舰 / 高端 / 主流 / 入门（按 Time Spy 绝对分） |
| 6 | 专业显卡·AMD | FireGL → RDNA3 10 行（2000–2026） | 同上 |
| 7 | 专业显卡·Intel | Alchemist / Battlemage | 同上 |
| 8 | 计算卡·NVIDIA | Tesla K10 → B200 共 9 行 | 旗舰 / 高端 / 主流 / 入门 / 无 Time Spy |
| 9 | 计算卡·AMD | FirePro S → MI350 共 6 行 | 同上 |
| 10 | 计算卡·Intel | SG1 / Flex / Max 共 4 行 | 同上 |
| 11 | 计算卡·华为 | Atlas 200 → Atlas 350 共 12 款 | 全部无 Time Spy |
| 12 | 移动显卡·NVIDIA | 架构代际 14 行（2001–2026） | 同 NVIDIA 桌面 |
| 13 | 移动显卡·AMD | 架构代际 12 行（2001–2026，含 RDNA 3.5 核显） | 同 AMD 桌面 |
| 14 | 移动显卡·Intel | Xe-LP / Alchemist / Xe2-LPG / Xe-LPG+ / Xe3 | 独显旗舰·主流·入门 / 核显高·中 |
| 15 | 桌面CPU·Intel | 22 行（2000–2026） | 9 系 / 7 系 / 5 系 / 3 系 / 入门 |
| 16 | 桌面CPU·AMD | 18 行 | R9 / R7 / R5 / R3 / 入门 |
| 17 | 服务器CPU·Intel | Xeon 2000–2024 共 17 行 | 旗舰 ≥70000 / 高端 40000–70000 / 主流 18000–40000 / 入门 <18000 |
| 18 | 服务器CPU·AMD | Athlon MP → EPYC Turin 共 12 行（2000–2024） | 同上 |
| 19 | 移动CPU·Intel | 22 行（2000–2026） | 同 Intel CPU |
| 20 | 移动CPU·AMD | 17 行（2000–2026，含 Zen 5 Halo / Ryzen AI Max+） | 同 AMD CPU |
| 21 | 手机SoC·高通 | 芯片代 13 行（2014–2026） | 骁龙 8 系 / 8s·7+ 系 / 7 系 / 6·4 系 |
| 22 | 手机SoC·联发科 | 10 行 | 天玑 9 系 / 8 系 / 7 系 / 6 系·曦力 |
| 23 | 手机SoC·苹果 | 12 行 | A 系（iPhone）/ M 系（Mac）/ 其他 |
| 24 | 手机SoC·华为 | 9 行 | 麒麟 9 系 / 8 系 / 7 系 |
| 25 | 手机SoC·三星 | 11 行 | Exynos 2 系 / 1 系 / 9 系 / 7·8 系 |
| 26 | 手机SoC·紫光展锐 | 6 行 | T9·T8 系 / T7 系 / T6 系 / SC 系 |
| 27 | 手机SoC·谷歌 | 5 行 | Tensor 系 |
| 28 | 手机SoC·小米 | 2 行 | 玄戒 O 系 |
| 29 | 游戏机·掌机 | 6 个发售世代 | 家用主机 / 混合·掌机 / PC 掌机 |
| 30 | 说明 | — | 口径、着色、合并规则、短板、来源 |

手机 8 张表按**厂商产品线**分列：每家的第一列都是自家旗舰线（骁龙 8 系 / 天玑 9 系 / A 系 / 麒麟 9 系 / Exynos 2 系 / T9 / Tensor / 玄戒 O）。所以跨表「同列对同列」，就能比同定位芯片的历代演进。

## 数据校验（2026-12）

70 批并行子代理逐条核对了 1185 个条目，共发现 198 处差异（high 88 / medium 90 / low 20）；终审后已落 73 条修正，其中单一分数修正 51 条，另有 23 条结构改动待人工处理。手机 SoC 优先极客湾 SOCPK/Geekerwan 的 Geekbench 6 多核（×0.95 折算 R23）；极客湾没有桌面 CPU/显卡/专业卡/服务器的公开天梯，这些改用 CPU-Monkey、TechPowerUp、Notebookcheck、TopCPU 交叉。明细见 [`data/verify/report.md`](data/verify/report.md)。

## 分数口径

| 平台 | 基准 |
|---|---|
| 桌面 / 移动 / 专业显卡 | 3DMark Time Spy Graphics |
| 桌面 / 移动 / 服务器 CPU | Cinebench R23 多核（服务器为单路） |
| 手机 SoC | Geekbench 6 多核 × 0.95 折算为「R23 多核等效」 |
| 游戏机 / 掌机 | 同规格桌面硬件映射的 Time Spy / R23 等效分，k ≈ 990 TS/TFLOPS，带 `≈` 为估算 |

- **为什么手机要折算**：手机不跑 Cinebench，若各用各的分数，就没法和 PC 放在同一把尺子上。折算系数取自三颗标定样本（M4 10 核 14987→13833 = 0.92、M1 8035→7782 = 0.97、M1 Max 12480→12440 = 1.00），取 0.95。折算只是量级对照，误差 ±10%；显卡侧的 Wild Life Extreme / Steel Nomad Light 原始分留在 `data/soc.csv`（两套不可跨行比较）。
- **手机列的「定位」不看跑分，看厂商对标**：华为年年有麒麟 9 系旗舰，被制裁后只有 5486 分也仍在旗舰栏；高通每年把上代旗舰改名次旗舰再发新旗舰，所以同一列是同一产品线的历代接续；9070 XT 是 AMD 自述的错位竞争，同理不算旗舰。
- **色标统一**：29 张表共用一套绝对档位 `1000 / 2000 / 4000 / 8000 / 16000 / 32000`（二倍递增），格内取家族最高分着色。红色不表示「本表第一」，只表示绝对分 ≥ 32000——手机折算后天花板 14160（黄），够不到红色，除非哪天有手机能在 R23 上正面击败 7900X（29,242）。

## 数据来源

- 显卡 / CPU 矩阵：TopCPU.net 2026-11 榜单快照（6 个榜单 + 55 个分类页、2376 个型号）。
- Intel 独显、摩尔线程、景嘉微、砺算：TopCPU + 厂商官网 + 媒体实测，见 `data/gpu_intel_cn.csv`（43 条，27 条有可信 Time Spy 分）。
- 手机 SoC：极客湾 SOCPK（83 条）+ NanoReview 聚合（186 条），见 `data/soc.csv`（300 行）。
- 游戏机 / 掌机：Digital Foundry 与各站实测换算，见 `data/console.csv`（23 行）。

## 相对 v1 修了什么

1. **拆表**：4 张混排表 → 12 张按厂商 / 平台拆分的矩阵 + 3 张证据表。
2. **修排序**：v1 用「标准版分数」排序、却显示「家族最高分」，导致 5 处错位；本版一律按家族内最高分排序，`scripts/qa_v2.py` 每次构建校验。
3. **修平台串台**：Core Ultra 5 322/325/332/335 是 Panther Lake 移动 SKU，源站错标为桌面，已剔除并入移动表。
4. **不再保留比例列**：v1 的「相对桌面旗舰 %」分母取非 K 标准版，出现过 117% 这种自相矛盾的值。
5. **扩域**：新增 Intel 独显、国产显卡（摩尔线程 / 景嘉微 / 砺算 / 格兰菲 / 芯动 / 天数 / 兆芯）、手机 SoC（8 家厂商、270 颗）、游戏机与掌机（23 台）。
6. **坐标与色标统一**：AMD 的 CPU / 显卡表原来「弱→强」反排，现全部改为行由新到旧、列由强到弱；手机表原来自带 500–12000 的独立分档，现与 CPU / 显卡共用同一套绝对色标。
7. **手机表按厂商拆开**：原来一张表把 8 家厂商混在格里、格内最多塞 3 家互相挤掉；现在每家一张，格内只看自家历代芯片。同时删掉了 271 行的扁平「全量」表。
8. **国产显卡转矩阵**：原来 18 条扁平清单，现在按年份 × 档位排；只有 3 张卡有可信 Time Spy 分（砺算 LX 7G100 7582、MTT S80 3452、MTT S70 ≈3011），其余 15 张只列型号不给分。
9. **9950X3D2 改用零售值**：源站 38579 是 HWBot 风冷工程样片成绩（撞 95–96 °C 温度墙），零售实测换算 ≈44,500，表中记 `~44500`。

## 已知短板

- 手机 SoC 2014–2017 段偏弱：Geekbench 6 2019 年才发布，老芯片只有 GB5 / GFXBench 间接值，误差 ±20–30%，26 颗无 GB6 分。
- 景嘉微 JM9 / JM11 只有 DX11 驱动，跑不了 Time Spy，只列型号不给分；摩尔线程 S80 需 PES 270.90+ alpha 驱动才有 DX12。
- GB6 × 0.95 折算吸收不了不同架构的 IPC 差异，只能当量级对照。
- 手机按「产品线」分列后，跨厂商要同列对同列：华为旗舰 5486 分与苹果 A20 Pro 12194 分同为各自旗舰，差距是被制裁的真实代价，不是排错档。
- 「桌面显卡·Intel」的工作站 Pro 是独立产品线，不参与消费级排序，故排在最后一列。
- 早期（2003–2013）CPU / 显卡 的带 `~` 数值为估算，误差 ±30%–100%，只用于判断档位落点。
- 尚未生成 29 张表的完整海报（`posters/_probe` 下有几张试渲染）。

## 仓库结构

```
gpu-cpu-tiers/
├─ CPU-GPU-SoC_代际档位表_v2.xlsx    成品表（29 张数据表 + 说明）
├─ CPU-GPU-SoC_代际档位表_v2.univer  维护副本，改表改这个再导出
├─ docs/                             GitHub Pages 静态站（main /docs）
│  ├─ index.html · styles.css · app.js
│  └─ data.js                        由 xlsx 生成，勿手改
├─ lib/                              npm 包
│  ├─ index.js · cli.js
│  └─ data.json                      由 xlsx 生成，勿手改
├─ data/                             原始分（CSV / 抓取 JSON / 核对报告）
├─ gen_v2/                           旧流水线的中间 JSON
└─ scripts/                          生成脚本；build_site_data.py 是站点与包的数据源
```

## 修改与复现

> ⚠️ `scripts/` 里的 Python 流水线只到 **16 表**版本（没有手机按厂商拆表、没有国产显卡矩阵、没有行序翻转后的手改），且依赖外部原始数据目录。当前 22 表成品是在 `CPU-GPU-SoC_代际档位表_v2.univer` 上直接改、再导出覆盖 xlsx 的。要再改，请改 `.univer` 再导出，不要直接重跑脚本。

改完 xlsx 后，一条命令同步网页与 npm 包的数据：

```bash
python scripts/build_site_data.py      # 读 xlsx → docs/data.js + lib/data.json
npm test                               # 校验条目数与关键查询
```

站点与包的查询逻辑（搜索排序、桌面等效、档位判定）在 `docs/app.js` 与 `lib/index.js` 各有一份，两者互不依赖：

```
scripts/split_base.py      # 从原始 gpu-cpu-tiers/gen/table_*.json 拆出 gen_v2/*
scripts/fix_platform.py    # 剔除桌面表里误标的 Panther Lake 移动 SKU
scripts/fix_scores.py      # 9950X3D2 换用零售实测折算值（带 ~）
scripts/build_extra.py     # Intel / 国产显卡
scripts/build_extra2.py    # 手机 SoC（GB6×0.95 折算）/ 游戏机
scripts/build_v2.py        # 组装 16 表 xlsx（含坐标翻转、统一色标）
scripts/qa_v2.py           # 家族数上限 / 排序 / 着色校验
scripts/soc_vendor_tiers.mjs   # 手机按厂商拆表（只读 data/soc.csv）
scripts/build_site_data.py     # 22 表 xlsx → 站点 / npm 包数据（当前主路径）
```

## 声明

- 测速分数均为公开实测 / 第三方站点数据的整理与折算，用于判断**代际与档位**，不是精确性能对比；选型请以具体评测为准。
- 厂商名称、产品名与商标归各自权利人所有；数据版权归原站（TopCPU.net、极客湾 SOCPK、NanoReview、Digital Foundry 等）。
- 代码以 MIT 许可发布（`LICENSE`）；表格排版、分档整理与生成数据以 CC BY 4.0 发布（`LICENSE-DATA`），转载注明出处即可。
