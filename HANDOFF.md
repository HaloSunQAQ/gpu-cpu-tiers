# 交接文件 · gpu-cpu-tiers 档位表 / 查询站 / npm 包

> 给**新对话智能体 / 下一位接手者**的第一份阅读材料。README.md 面向用户介绍项目；本文件讲**现在是什么状态、怎么安全地改、哪些坑已经踩过**。
> 最后更新：2026-12-25。数据生成时间：2026-12-22 20:36（`docs/data.js` 的 `generatedAt`）。

## 0. 先看这 8 条（TL;DR）

1. 目录 `C:\Users\user\Desktop\项目助手\gpu-cpu-tiers\`，自己就是 git 仓库（`main`），工作区干净，最新提交 `759039d`，已 push 且 Pages 已上线。
2. 成品：**29 张数据表 + 说明页，1253 个型号（1208 有分数 / 45 无分数）**；xlsx 共 30 个工作表（29 数据表 + 说明）。
3. 线上三处：GitHub <https://github.com/HaloSunQAQ/gpu-cpu-tiers>、Pages <https://halosunqaq.github.io/gpu-cpu-tiers/>、npm `gpu-cpu-tiers@1.4.2`（已 stage 待批准；已发布最新 1.4.1）。
4. **不要再用 `CPU-GPU-SoC_代际档位表_v2.univer` 当数据源**——它停在 25 张表时代，早已落后。现在的真实源是 `CPU-GPU-SoC_代际档位表_v2.xlsx`（用 openpyxl 直接改是安全的，已验证往返不掉样式；`.univer` 若导出覆盖会丢数据）。
5. 有 **9 张表是从 `data/extra_sheets.json` 重建的**：专业显卡 ×3、服务器 CPU ×2、计算卡 ×4。改这 9 张请改 JSON（或 `data/research/*.json` 后合并），再跑 `python scripts/build_extra_sheets.py`；直接改 xlsx 里这 9 张会被下次重建冲掉。
6. 任何 xlsx / JSON 改动之后，必须跑 `python scripts/build_site_data.py` 重新生成 `docs/data.js` 和 `lib/data.json`，再 `npm test`。
7. 本机 `git push` 不走系统代理，需要 `git -c http.proxy=http://127.0.0.1:7897 push`（端口从系统代理设置里确认）。
8. 上一轮全校验还有 **22 条结构性修正（改名/换行/删变体）没落表**，见 §7 和 `data/verify/report.md`；这是下一步最明确的待办。

---

## 1. 位置与定位

- 工作区：`C:\Users\user\Desktop\项目助手\`。外层 `项目助手\.git` 没有提交，`.gitignore` 忽略本目录；**所有 git 操作在 `gpu-cpu-tiers\` 里做**。
- 工作区 `AGENTS.md` 要求维护 `C:\Users\user\Desktop\项目助手\项目列表.md`（里面有本项目的计数与版本，改动数据量后顺手同步）。
- 项目定位：一张「**同一把尺子 + 同一套版式 + 每张表只看一家**」的硬件档位表。把 CPU / 显卡 / SoC / 游戏机 的跑分折算成可横向比较的档位，配色取绝对分；并提供静态查询站、npm 包 + CLI。
- 线上入口：
  - GitHub 仓库：<https://github.com/HaloSunQAQ/gpu-cpu-tiers>（public，`main`，Pages 源 = `main` 的 `/docs`）
  - 站点：<https://halosunqaq.github.io/gpu-cpu-tiers/>
  - npm：<https://www.npmjs.com/package/gpu-cpu-tiers>，已发布 latest `1.4.1`，1.4.2 已 stage 待批准

---

## 2. 当前状态快照（2026-12-26）

| 分组 | 工作表（xlsx 内部名） | 行数 | 条目数 |
|---|---|---:|---:|
| 桌面显卡 | 桌面GPU·NVIDIA / 桌面GPU·AMD / 桌面GPU·Intel / 桌面GPU·国产 | 15 / 14 / 2 / 8 | 95 / 85 / 5 / 19 |
| 专业显卡 | 专业显卡·NVIDIA / 专业显卡·AMD / 专业显卡·Intel | 13 / 11 / 2 | 52 / 42 / 8 |
| 计算卡 | 计算卡·NVIDIA / 计算卡·AMD / 计算卡·Intel / 计算卡·华为 | 9 / 6 / 5 / 6 | 35 / 17 / 9 / 13 |
| 移动显卡 | 移动GPU·NVIDIA / 移动GPU·AMD / 移动GPU·Intel | 14 / 12 / 5 | 59 / 41 / 10 |
| 桌面 CPU | 桌面CPU·Intel / 桌面CPU·AMD | 22 / 18 | 130 / 103 |
| 服务器 CPU | 服务器CPU·Intel / 服务器CPU·AMD | 17 / 12 | 54 / 53 |
| 移动 CPU | 移动CPU·Intel / 移动CPU·AMD | 22 / 17 | 124 / 87 |
| 手机 SoC | 手机SoC·高通 / 联发科 / 苹果 / 华为 / 三星 / 紫光展锐 / 谷歌 / 小米 | 13 / 10 / 12 / 9 / 11 / 6 / 5 / 2 | 76 / 84 / 23 / 26 / 27 / 15 / 6 / 2 |
| 游戏机 | 游戏机·掌机 | 6 | 20 |
| **合计** | **29 张数据表 + 说明** | | **1320 条（1266 有分 / 54 无分）** |

- `package.json`：`version 1.4.2`，`npm test` = `node scripts/test_package.js`，当前输出 `ok · 1320 个型号 · 7 档色标`。
- 覆盖时间：桌面 CPU / 显卡 / 专业显卡 / 服务器 CPU 从 **2000 年**到 2026 年；移动独显从 2001/2002 年起；手机 SoC 从 2014 年起。
- 最近新增（2026-12-26 补漏，+67 条）：**R5 8400F / 8600G / 8500G、R7 7700X3D、R5 7500X3D、R3 3100、R5 3500X、R5 3400G、R3 3200G、Athlon 3000G**；桌面 Intel **i5-13400/F、Ultra 5 225/F、Ultra 3 205、Core 5 120、i7-4770/4790、i5-4590、i7-3770、i5-3470、i7-2600、i5-2400、i3-10100/F、Pentium G4560**；移动 **Ultra X9 388H、Ultra 7 366H/356H、Ultra 7 251HX、Core 9 270H、Core 5 220H、i7-13620H、i5-13420H、i7-10750H、i5-10300H、R9 365/465/HX 375、Ryzen AI Max+ 388、R7 8840HX、7735HS**；显卡 **RX 9050、GTX 1050 3GB、RTX 3050 6GB Laptop、GTX 950M、GT 940M、Radeon 8050S**；专业卡 **RTX A4500/A5500、Quadro RTX 8000、RTX PRO 4500 Blackwell、Radeon PRO W7700、Radeon AI PRO R9700**；服务器 **EPYC 9655P/9575F**；计算卡 **B300、H800、H20、L20、A100 SXM4 80GB、V100 32GB、MI355X、MI350P、Gaudi 3、昇腾 950DT**。
- npm 版本历史：1.0.0/1.0.1 于 11-27 发布；1.0.2 12-02；1.1.0–1.4.0 于 12-14 集中发布；1.4.1 于 12-24 发布。**当前没有已知的待批准 staged 版本**。

---

## 3. 文件地图

```
gpu-cpu-tiers/
├─ CPU-GPU-SoC_代际档位表_v2.xlsx     ← 唯一的数据源（30 sheets：29 数据表 + 说明）
├─ CPU-GPU-SoC_代际档位表_v2.univer   ← 已过时（25 表时代），只作历史遗留，别再用来导出
├─ HANDOFF.md                          ← 本文件
├─ README.md                           ← 面向用户：表清单、口径、来源、用法（注意：里面仍有几处旧的「改 univer / 22 表 / 16 表流水线」说法，以本文件为准）
├─ package.json                        ← npm 包；files 只发 lib/ + README + LICENSE*
├─ LICENSE / LICENSE-DATA              ← 代码 MIT / 数据 CC BY 4.0
├─ docs/                               ← GitHub Pages 静态站（无构建步骤）
│   ├─ index.html / styles.css / app.js
│   ├─ i18n.js                         ← 运行时多语言（Edge 翻译 → Google 回退）
│   ├─ data.js                         ← 生成文件，勿手改
│   └─ preview-*.png                   ← 旧预览图
├─ lib/
│   ├─ index.js                        ← npm API：find / level / tierOf / format
│   ├─ cli.js                          ← npx gpu-cpu-tiers <型号>
│   └─ data.json                       ← 生成文件，勿手改
├─ data/
│   ├─ extra_sheets.json               ← 9 张「规格重建表」的定义与全部型号（见 §4.2）
│   ├─ research/*.json                 ← 各轮补档的调研结果（原始 JSON，含来源 note）
│   ├─ verify/                         ← 全校验的过程数据、终审决定、最终报告 report.md
│   ├─ extra_gpu_rows.json / extra_cpu_rows.json / extra_mobile_gpu_rows.json ← 历史插行用配置
│   └─ 其它（soc_raw.json、gpu_intel_cn_raw.json、*.csv 等）← 早期流水线数据，留作来源
├─ scripts/
│   ├─ build_site_data.py              ← 主生成器：xlsx → docs/data.js + lib/data.json
│   ├─ build_extra_sheets.py           ← 按 extra_sheets.json 重建 9 张表
│   ├─ merge_research.py               ← 把 4 个 research JSON 合并进 extra_sheets.json（专业卡 + 服务器 CPU）
│   ├─ append_old_gpu_rows.py          ← 历史：往现有表底部插老行（行高/样式/脚注合并的处理可参考）
│   ├─ apply_score_fixes.py            ← 一次性：应用校验终审里的 51 条分数修正
│   ├─ test_package.js                 ← npm test
│   └─ 其余（build_v2.py、build_extra*.py 旧版、fix_*.py、qa_v2.py、soc_vendor_*.mjs 等）← 旧 16 表流水线，**不要重跑**
├─ gen_v2/                             ← 旧流水线的中间 JSON
├─ posters/_probe/、_scratch/、_crop.png、__pycache__/ ← 已被 .gitignore 忽略，别提交
```

---

## 4. 数据链路与修改方式

### 4.1 总链路

```
CPU-GPU-SoC_代际档位表_v2.xlsx ──(python scripts/build_site_data.py)──> docs/data.js（站点）
                                                              └───────> lib/data.json（npm 包）
```

- 站点和 npm 的查询/解释逻辑是**两份独立实现**：`docs/app.js` 的 `levelHTML()/nearestRef()/matchScore()` 与 `lib/index.js` 的 `explanationOf()/nearestRef()/matchScore()`。修改口径两边都要改。
- `docs/data.js`、`lib/data.json` 都**不要手改**，重跑生成器会覆盖。

### 4.2 改那 9 张「规格重建表」（专业显卡 / 服务器 CPU / 计算卡）

- 名单：`专业显卡·NVIDIA`、`专业显卡·AMD`、`专业显卡·Intel`、`服务器CPU·Intel`、`服务器CPU·AMD`、`计算卡·NVIDIA`、`计算卡·AMD`、`计算卡·Intel`、`计算卡·华为`。
- 这 9 张的全部内容在 `data/extra_sheets.json` 的 `sheets[]` 里，`scripts/build_extra_sheets.py` 会**删除同名工作表并按 JSON 重建**（所以直接改 xlsx 这些表会被冲掉）。
- 一条 sheet 的结构：`name/title/subtitle/axis/group/groupColor/after/thresholds/columns/colWidth/maxPerCell/replace/footnote/models`。
  - `models[]`：`{arch, year, model, score, est}`；`score: null` 允许，但只有 `unscored: true` 的表（计算卡 4 张）才收进最后一列「无 Time Spy 成绩」，其余表 null 会被跳过。
  - `thresholds` 三档切分（旗舰/高端/主流/入门）；服务器 CPU 用 `[70000,40000,18000]`，专业卡/计算卡用 `[16000,8000,4000]`；计算卡表 `columns` 第 5 列固定「无 Time Spy 成绩」。
  - `maxPerCell`：这 9 张都是 8（原表是 3），因为补录后每格型号多。排序按分数升序（进入最后一个无分列的不参与）。`rows` 行序按每个 arch 的最新年份降序。
- 改完 JSON 跑：

```powershell
python scripts/build_extra_sheets.py
python scripts/build_site_data.py
npm test
```

  `build_extra_sheets.py` 会先备份原表到 `%TEMP%\gpu-v2-before-extra.xlsx`，可脚本传参 `xlsx路径 配置路径`（默认 `data/extra_sheets.json`）。
- `data/research/` 11 个文件（pro-nv 35 / pro-amd 30 / xeon-old 25 / opteron-old 24 / desktop-gpu-2000 19 / mobile-gpu-old 27 / mobile-cpu-2000 10 / tesla-nv 29 / instinct-amd 15 / dcgpu-intel 8 / ascend-hw 12）。`merge_research.py` 只自动合并前 4 类（专业卡 + 服务器 CPU）；**计算卡 4 张**是当时直接写进 `extra_sheets.json` 的，改计算卡请直接改 JSON。
- 计算卡口径：能跑 Time Spy 的放绝对分列；A30/A100/A800/H100/H200/B200、MI100+、全部昇腾放「无 Time Spy 成绩」列（TCC / 无显示输出 / 无驱动），不编分。计算卡分数≠AI 算力。

### 4.3 改其余 20 张表 + 说明页

- 直接改 `CPU-GPU-SoC_代际档位表_v2.xlsx`，用 Python（openpyxl）最稳。openpyxl 往返会保留合并、行高、列宽、字体、填充；**唯一差异是空字符串 `''` 会变 `None`**，无碍。
- 插入行的正确姿势（参考 `scripts/append_old_gpu_rows.py`）：
  1. `unmerge` 脚注所在合并区（否则插行后合并区不跟着走）；
  2. `ws.insert_rows(起始行, n)`；
  3. 从相邻行复制样式：`new._style = copy(old._style)`，再设置值与 `alignment`、`fill`、`font`、`row_dimensions[r].height`；
  4. 重新 `merge_cells` 脚注（行号 + n）；
  5. 更新脚注文字（说明新增行口径）。
- **自己写 cell 文字时必须同时重设 fill 和 font 颜色**：否则会出现白底 bug（2026-12-09 移动GPU 出现白格，原因就是加了型号没补色标）。颜色规则：
  - `max(单元格所有分数)` 落在 `1000/2000/4000/8000/16000/32000` 哪档，填对应色：
    `<1000 #1976D2`（白字）、`1000–2000 #4FC3F7`、`2000–4000 #4DB6AC`、`4000–8000 #9CCC65`、`8000–16000 #FDD835`、`16000–32000 #EF6C00`（白字）、`≥32000 #C62828`（白字）；无分/空格 `#E7F1EA` 或 `#F2F7F4`。xlsx 里存成 `FFRRGGBB`。
  - **注意别把型号里的数字当分数**（如 "GeForce 8800M GTX" 的 8800）；只有「纯分数行」才算：`^~?\d[\d,]*(?:\s*/\s*~?\d[\d,]*)*$`。
  - 空单元格的 `#E7F1EA`（浅灰接近白）是正常空位，不是 bug。
- 工作表名是内部 id，保留 `GPU` 字样（`桌面GPU·NVIDIA` 等）；站点显示「桌面显卡」靠 `scripts/build_site_data.py` 的 `cn_label()`，不要改表名。
- 添加**新表**时除了 xlsx 还要同步三处，否则会出现「数据在但侧栏看不到」：
  1. `scripts/build_site_data.py` 的 `SHEETS` 映射（sheet 名 → ruler/platform/vendor/ruler 文案）；
  2. `docs/app.js` 的 `ORDER`（平台筛选顺序）与 `GROUPS`（侧栏分组）——**2026-12-09 计算卡·华为 就因漏加 GROUPS 没显示**；
  3. `README.md` 的 29 表清单与行数。`说明` 工作表的表索引也应更新。
- `scripts/` 里旧的 `build_v2.py`、`build_extra.py`、`build_extra2.py` 等是 16 表时代流水线，依赖外部原始目录、会冲掉后来的改动，**不要跑**。

### 4.4 新加型号 / 分数时，用什么来源

- **手机 SoC**：优先**极客湾 SOCPK / Geekerwan**（<https://www.socpk.com/geekbench-6>）的 Geekbench 6 多核，项目分 = GB6 多核 × 0.95 → R23 等效；Geekerwan 没有的再退 NanoReview / 厂商规格。**注意极客湾没有桌面 CPU、独立显卡、专业卡、服务器的公开天梯**——别硬套，这些品类用 CPU-Monkey / TechPowerUp / Notebookcheck / TopCPU / StorageReview / 官网交叉。
- **移动 CPU**：Notebookcheck 移动处理器榜的 Cinebench R23 多核中位数最常用；同型号功耗墙差异大，note 要写口径。
- **显卡**：3DMark Time Spy **Graphics 显卡分**（不是总分，也不是整机分）；不存在的型号/null 不编分。
- 找不到可靠来源：置 null 或带 `~` 估算并在页脚/脚注写锚点；不要用同一聚合站对同一型号给出互相矛盾数字的那种（如 fpsbench 对 AI Max+ 495 的 35,061 / 22,366 / 26,438）。AI Max+ 495 最终取 120W 实测 37,394；AI Max+ 395 取 Notebookcheck 中位数 35,270；Radeon 8060S 11,072、8065S 11,458（Time Spy Graphics）。
- 新增型号时注意同名变体：单元格内用「`/` + U+200B 零宽空格」连接变体，分数按顺序对应（如 `Ryzen AI Max+ 395/​Ryzen AI Max+ PRO 395` 下一行 `35270/​35061`）。生成器按 `\u200b` 切，不要用普通 `/`。

### 4.5 生成与验证命令

```powershell
cd "C:\Users\user\Desktop\项目助手\gpu-cpu-tiers"
python scripts/build_site_data.py          # 可选参数：其它 xlsx 路径（测试用）
npm test                                    # 期望：ok · 1253 个型号 · 7 档色标（数字随改动变）
python -m http.server 8811 --bind 127.0.0.1 -d docs   # 本地预览 http://127.0.0.1:8811/
```

- 快速无头检查（本机 Edge 路径 `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`）：
  `msedge --headless=new --disable-gpu --user-data-dir=%TEMP%\edge-test --virtual-time-budget=9000 --dump-dom "http://127.0.0.1:8811/?q=AI%20Max%2B%20495"` → 在输出 HTML 的 `results-summary` / `article.card` 里看命中与分数；记得用完删 `%TEMP%` 临时文件与 profile。Playwright MCP / browser 工具在会话中不一定可用，无头 Edge 一直可用。
- 节点语法检查：`node --check docs/app.js`、`node --check docs/i18n.js`。

---

## 5. 口径与展示规则（不能破）

1. **左上角 = 最新 + 最强**：行由上到下由新到旧，列由左到右由强到弱；新表照此。
2. **一张表只放一家厂商**（国产显卡例外：产品线少，按年份合表）。
3. **色标是绝对分，不是本表归一**：`<1000 / 1000–2000 / 2000–4000 / 4000–8000 / 8000–16000 / 16000–32000 / ≥32000`（二倍递增，深蓝→深红）。红色只表示绝对分 ≥32000，不代表「本表第一」；手机 SoC 天花板 ~14160，所以手机表永远只有蓝到黄，不应出现橙、红。
4. **手机列按厂商产品线定位，不看跑分**：麒麟 9 系被制裁后分数低仍是旗舰栏；高通每年把上代旗舰改名次旗舰；9070 XT 是 AMD 自述的错位竞争。手机厂商 8 张表列 = 高通 8 系 / 8s·7+ / 7 系 / 6·4；联发科 天玑 9 / 8 / 7 / 6·曦力；苹果 A / M / 其他；华为 麒麟 9 / 8 / 7；三星 Exynos 2 / 1 / 9 / 7·8；紫光展锐 T9·T8 / T7 / T6 / SC；谷歌 Tensor；小米 玄戒 O。
5. **分数口径**：
   - 桌面 / 移动 / 服务器 CPU：Cinebench **R23 多核**（服务器为**单路 1P**）。
   - 桌面 / 移动 / 专业显卡 / 计算卡：3DMark **Time Spy Graphics**（显卡分，不是总分）。
   - 手机 SoC：Geekbench 6 多核 × 0.95 → R23 等效。
   - 游戏机 / 掌机：同规格桌面硬件映射等效分，k ≈ 990 TS/TFLOPS。
   - 带 `~` / `est=true` 的是估算或折算（老硬件、无实测）。
6. **服务器 CPU 表**：列按 `≥70000 旗舰 / 40000–70000 高端 / 18000–40000 主流 / <18000 入门`；因为 R23 只支持 128 核/256 线程，**双路数据不能除以 2**；跨实验室差异 ±15%，只用于档位排序。页面卡片对服务器 CPU 的「水平」文案特殊：`全站 CPU 第 X / N；约为桌面旗舰 … 的 Y 倍`（`docs/app.js` 的 `levelHTML`）。
7. **专业显卡 / 计算卡**：列按绝对分切 `≥16000 旗舰 / 8000–16000 高端 / 4000–8000 主流 / <4000 入门`；列的「相对定位」与本表内颜色（全站绝对档位）不必一致。2000–2015 的专业卡大多跑不了 Time Spy，都是折算估算（`~`、`est=true`）。
8. **列/行显示命名**：站点显示层「移动 CPU」显示为「移动端 CPU」（`docs/app.js` 的 `PLATFORM_LABELS`）；xlsx 里 `挂机/CPU` 名称保持内部原名；xlsx 脚注会显示在表下方。生成器把显示层的「桌面 GPU / 移动 GPU / 国产 GPU」替换成「显卡」等（见 `cn_label()`），文件内「CPU-GPU」不替换。
9. **各表行序 / 列头**：桌面 GPU·NVIDIA 列 `TITAN / 90 / 80 / 70 / 60 / 50 / 30·GT`；AMD `900 / 800 / 700 / 600 / 500·400`；移动 GPU·NVIDIA 同 NVIDIA 桌面；移动 GPU·AMD 列 `900 / 800 / 700 / 600 / 500·400`，**2025–2026 的 Radeon 8060S / 8065S 核显放在最上行的「800」列并在名称里标「(核显)」**；移动 GPU·Intel 有自己的 `独显旗舰 / 独显主流 / 独显入门 / 核显高 / 核显中`。

---

## 6. 站点与 npm 包

### 6.1 站点（`docs/`，纯静态，无构建）

- 三个视图：搜索（默认）、分档表（`view=tables`，可带 `sheet=表名` 定位）、方法与来源（`view=about`）；`app.js` 的 `syncURL()` 同步 URL，并保留 `lang` 参数。
- URL 参数：`?q=型号`、`?view=tables&sheet=桌面GPU·NVIDIA`（中文要 URL 编码）、`?lang=en|ja|ko|zh-Hant`、`?mt=google|edge`。
- **运行时多语言**（`docs/i18n.js`）：把含中文的文本节点/属性批量发给 Edge 免 key 翻译接口（`edge.microsoft.com/translate/translatetext`）；失败自动切 Google 免费 `translate_a/single`；两边都失败恢复中文并 toast「翻译服务暂时不可用」。不生成译文文件。说明文案已改成「由 Microsoft 翻译提供；失败时自动改用 Google 翻译」。按钮固定显示 **Language**（不显示当前语言，当前语言在菜单里）。不要把语言选择写死；`localStorage` key `tiers-lang`。
- 侧栏分组由 `docs/app.js` 的 `GROUPS` 决定，依次：桌面显卡、专业显卡、计算卡、移动显卡、桌面 CPU、服务器 CPU、移动端 CPU、手机 SoC、游戏机 / 掌机。新增表必须加进 GROUPS 和 ORDER，否则搜得到但侧栏看不到（华为计算卡的前车之鉴）。
- 平台筛选 chips 顺序 `ORDER = ['桌面 CPU','服务器 CPU','移动 CPU','手机 SoC','桌面显卡','专业显卡','计算卡','移动显卡','游戏机 / 掌机']`。
- 色标/表结构/单元格底色全部来自生成的 `docs/data.js`（由 xlsx 读出的）；深色主题下空格/表头底色 CSS 处理。修完数据记得强刷（Ctrl+F5）验证页面，GitHub Pages 部署约 30 秒延迟。
- 显示修复记录：`pctOf()` 对 <1% 输出 `<1%`（否则 Radeon 8500 42 分 vs RTX 5090 48052 显示 0%）；`docs/styles.css` 有 `[hidden]{display:none!important}` 与 `color-scheme` 等。
- 不要手改 `docs/data.js`。

### 6.2 npm 包

- `lib/index.js`（find / level / tierOf / format）、`lib/cli.js`（`npx gpu-cpu-tiers <型号>`）、`lib/data.json`（生成）。`package.json` files 只含 `lib/` 的 3 个文件 + README + LICENSE*。
- `npm test` 跑 `scripts/test_package.js`，需要输出 `ok · N 个型号 · 7 档色标`。
- 当前 `1.4.2`（已 stage 待批准），registry latest = 1.4.1（2026-12-24 发布）。发版流程见 §9。

---

## 7. 数据校验（2026-12）结果与遗留

- 2026-12-26 补漏审计（用户问 R5 8400 + 检查全不全）：10 个子代理查漏，+67 条 → 1320 条（1266 有分 / 54 无分）。详见 `data/audit/report.md`；补录脚本 `scripts/add_cell_models.py`（配置在 `data/audit/additions_*.json`）。仍未补的缺口（HEDT/Threadripper、移动核显/MX、2025–26 掌机、2026 新 Ryzen 8000 refresh 等）也列在报告第四节。


- 上一轮用大量只读子代理做了全校验：当时 1185 条、70 批；共 198 条发现（high 88 / medium 90 / low 20）。
- 对 88 条 high 做了 8 批终审仲裁：**apply 73 / uncertain 10 / reject 5**。其中 **51 条数字分数修正项（去重后 46 个单元格）已全部落表**——`scripts/apply_score_fixes.py` 自动填了 41 个，另有 5 个位于变体格（R9 7900、i7-10700、Arc A370M、Arc A730M、GTX 1050）手动修正；**22 条结构改动尚未落表**（以 `data/verify/decisions/*.json` 为准；`report.md` 文本写 apply 74、且 RX 7600M 重复列了一次，是早期统计笔误，实际去重后 73 apply）。
- 典型已改分数：R9 7900 29,358→24,800；EPYC 7B12 129,660→55,635；Xeon Platinum 8380 45,000→40,200；RTX 5000 Ada 20,000→27,518；GTX 1050 移动 2,085→1,672；i7-10700 10,429→12,149。
- **待办的 22 条结构性修正**（详见 `data/verify/report.md` 与 `data/verify/decisions/high-*.json`）：
  - 手机SoC·谷歌：Tensor G2 → 行 `2022 · 1 颗`（G1 也要同步成 `2021 · 1 颗`）
  - 服务器CPU·AMD：EPYC 9375F / 9335 → 行 `EPYC Turin (Zen 5)`；EPYC 7J13 → 列 `旗舰`（需与分数一起重估）
  - 桌面CPU·AMD：R7 7800X → 变体标成 `R7 7800X3D（17762）`（实际是伪造型号，需人工确认删除还是保留）；R5 5500 → 变体 `GT = 10700`；`R7 5600X3D` → 改名 `R5 5600X3D`
  - 桌面CPU·Intel：Core 5 120F → 行 `2025 · Raptor Lake（Core 系列，LGA-1700）`；i9-10900 → 变体 `13293`；Processor N150 → 行 `2025 · Twin Lake`；i7-8705G → 行 `2018 · Kaby Lake G`
  - 桌面GPU·NVIDIA：9800 GT → 列 `60`
  - 移动CPU·AMD：R7 6800H → 变体 `13000`；R7 7435HS / R5 7535U → 行 `2023 · Zen 3+（Rembrandt 刷新）`；R7 5700U → 行 `2021 · Zen 2`；R3 7320U → 行 `2022 · Zen 2`
  - 移动CPU·Intel：Ultra 5 135U → 变体 `H（Ultra 5 135H）= 11876`
  - 移动GPU·AMD：RX 7600M → 变体 `XT: 9856`（注意与现有 7600M XT 已有 9856 可能重复）
  - 移动GPU·Intel：Iris Xe MAX (DG1) → 删变体（variants = []）
  - 移动GPU·NVIDIA：RTX 2060 → 变体 `Max Q: 5638`；GTX 1050 → 变体 `Max Q 1615`
  - 这些是「改名/换行/变体/删重」类，直接改 xlsx 的单元格文字会牵扯行合并/重复条目，务必一条条对照 `data/verify/results/*.json` 的原始证据，改完重建 + 浏览器抽查。
- 残余数据风险：2000–2015 的专业卡 / 服务器 CPU / 老显卡大多是估算（±15%–80%）；服务器 CPU 跨实验室 ±15%；手机 SoC 已优先极客湾，但老型号（2014–2017）GB6 样本少；校验只做了一轮，medium/low 未全部仲裁。
- 未收录但用户可能问的品类：骁龙 X2 Elite / Apple M 系列等 PC ARM SoC（当前「移动CPU」只有 Intel/AMD）；NVIDIA Rubin / Vera、Hygon DCU 等尚未上市或无量产跑分；消费级未发布传闻（Nova Lake-S、Zen 6、RX 9080 XT、RTX 50 Super 已取消）不收。

---

## 8. 踩过的坑

- **`.univer` 已过时**：25 表时代的产物，后续 i5-14490F/12490F、专业卡/服务器/计算卡、AI Max+ 全都不在。不要 univer_export 覆盖 xlsx。
- **openpyxl 直接改 xlsx 可行**，但改样式要同时设 `fill` 和 `font` 颜色（白字/深字按档位）；新增行必须处理合并区（见 §4.3）。复制样式用 `copy(old._style)`，不要只赋值 `font`。
- **填充色/单元格解析**：`build_site_data.py` 用单元格 `fill` 也算数据，别把整列底色调成「有数据」；无分列（计算卡第 5 列 / 国产 GPU 无成绩列）的颜色是灰蓝。生成器以「分数行取最大分数」着色——自己重刷颜色时必须只认纯分数行，否则 "8800 GTX" 的 8800 会把低端卡染成红/橙。
- **PowerShell 中文**：不要用 `echo '中文' > file` 或 `Out-File` 写 JSON/代码（会写成 UTF-16 或乱码）；用 `apply_patch`/`write` 工具，或 `python -` heredoc 读写 `encoding='utf-8'`。pwsh 读取中文显示偶尔乱码不影响文件。
- **新表四件套**：xlsx sheet 名 + `build_site_data.py` 的 `SHEETS` + `docs/app.js` 的 `ORDER/GROUPS` + `README` 清单/说明页索引。少一个就会出现「数据有、侧栏没有 / 平台筛选缺」。
- **变体分隔符**是 `/` + U+200B（零宽空格）；「纯数字型号」（GeForce 6600、Radeon 9550 等）靠下一行带 `~` 识别，生成器已有处理，不要改坏。`无 Time Spy 成绩` 列的「用 ` / ` 并列」型号要拆成独立家族。
- **「游戏机·掌机」数据从第 7 行开始**（多一行组头）；其它表从第 6 行开始。`build_site_data.py` 的 `DATA_START` 里只配了这张（旧的 `桌面CPU·特邀嘉宾` 已并入服务器表删除）。
- **服务器 CPU 分数不能除以 2**：R23 有 128 核/256 线程上限，双路数据本身被截断，不能当「双路÷2=单路」。单路数据没有时才用同架构估。
- **Git push 代理**：本机 git 不走 Windows 系统代理，`git push` 报 `Failed to connect to github.com:443` 时用 `git -c http.proxy=http://127.0.0.1:7897 push`；端口是现代理软件设置的（`HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings` 的 `ProxyServer`，当前 127.0.0.1:7897）。网络时好时坏，可稍后重试。GitHub API/MCP 有时也连不上，用 `web_fetch`/curl 代理或等一会。
- **npm 发布只认 passkey 网页审批**：CLI token 是 stage-only，`npm stage publish` 只暂存；要到 <https://www.npmjs.com/settings/halosun/staged-packages> 用安全密钥批准。`npm stage approve` CLI 只认 TOTP。别把 token / `~/.npmrc` / `*.tgz` 提交。**每次只 stage 一个最新版本**，旧 staged 版本请拒绝，避免误批。
- **浏览器缓存**：GitHub Pages 部署约 30 秒；无头验证用新 profile 或 `?v=时间戳` 避免旧 `data.js`。用户截图里侧栏没更新多因缓存，要求 Ctrl+F5。
- **`git status` 里勿提交 `_scratch/`、`posters/_probe/`、`_crop.png`、`__pycache__/`**（均已 gitignore，但别 `-f` 加进去）。
- **README 有过时句子**：README 第 38 行左右「改表在 univer 里改」、第 131 行目录树的「univer 维护副本」、第 145 行「流水线只到 16 表 / 当前 22 表」都是旧内容，尚未清理（只影响误导，不影响程序）。README 里的表清单/口径/新功能说明基本是新的；以本 HANDOFF 为准，顺手可修 README。

---

## 9. 发布流程

1. 改完数据 → `python scripts/build_site_data.py` → `npm test`；必要时本地 headless 验证搜索/表格。
2. 更新计数/版本：README、HANDOFF、`项目列表.md`（`1249`→等）、`package.json` version。当前最新 `1.4.1`；新改动按语义化升 `patch/minor`（不要重复使用已发布的 version）。
3. `git add -A` → `git commit -m "..."` → `git -c http.proxy=http://127.0.0.1:7897 push`。Pages 自动部署 `main /docs`，约 30 秒后线上生效；验证 `Invoke-WebRequest https://halosunqaq.github.io/gpu-cpu-tiers/data.js` 是否含新内容，或 headless 打开带 `?v=2` 的页面。
4. npm：`npm stage publish`（会输出 `staged with id ...`）→ 网页 staged-packages 批准（passkey）→ `npm view gpu-cpu-tiers version` 确认。当前 1.4.1 已发布。
5. 清理临时文件：`%TEMP%` 里的 `edge-*` profile、`live-*.html`、`gpu-extra-test*.xlsx` 等；本地预览服务器 `python -m http.server` 后台 job 用完 kill 掉。

---

## 10. 最近提交记录（供回溯）

```
759039d feat: 补录 Ryzen AI Max+ 395/495 及 Radeon 8060S/8065S 核显
9117341 fix: 重刷数据格色标，修复移动GPU白底
549a374 fix: 计算卡分组补上华为昇腾
74bab5b feat: 新增计算卡表（Tesla/Instinct/Intel/昇腾），收录 Tesla P40
2b1061c data: 全校验修正 51 条分数，加入校验报告
4a41019 chore: 移除临时测试配置
5ad2970 feat: 专业卡/服务器CPU/桌面移动显卡补到2000年
90bf0c3 feat: 专业显卡与服务器CPU独立成表，重排站点导航
bbc2814 feat: 补充 i5-14490F / i5-12490F 特供型号
4a41019 / 2b1061c ...
aca016a feat: 语言按钮固定显示 Language，更好识别
73f5422 feat: 微软翻译失败时自动回退 Google 翻译
5e11a48 feat: 站点支持运行时多语言（微软免 key 翻译按钮）
```

更早的 v2 重建（2026-11）、旧 v1 在 `desktop\聊天助手\` 只作历史对照。

---

## 11. 接手后建议的第一轮动作

1. `cd C:\Users\user\Desktop\项目助手\gpu-cpu-tiers; git status; npm test` 确认干净、测试绿。
2. 读 `data/verify/report.md`，决定是否把 22 条结构修正落表（优先：R7 5600X3D 改名、5700U/7435HS/7535U 行、Tensor G2 行、Iris XE MAX 删变体）。改完重跑生成器 + 抽查 + 升版本发布。
3. 清理 README 旧语句，避免下一个 agent 又被「用 univer」误导。
4. 新发布/补型号时，继续遵守：**只用可靠来源、拿不到就 null/标估算、不编分**；极客湾只做手机 SoC；一次改完跑生成器和测试。

一句话：**这张表的价值在「同一把尺子 + 同一套版式 + 每张表只看一家」——任何改动都不要破坏这三条。**
