# 交接说明 · 显卡 / CPU / SoC 代际档位表

> 给接手这个文件夹的人（或下一个 AI 会话）看的。README.md 讲**这张表是什么**，本文件讲**它现在是什么状态、怎么继续动它、别踩哪些坑**。
> 最后更新：2026-11-27

---

## 一、位置与定位

- 工作区：`C:\Users\user\Desktop\项目助手\`（AGENTS.md：本工作区用于放置发布到 GitHub 上的项目，每个项目独立文件夹）
- 项目目录：`项目助手\gpu-cpu-tiers\`，**它自己就是独立 git 仓库**（`main` 分支）。外层 `项目助手\.git` 没有任何提交，且 `.gitignore` 继续忽略本目录，不要往里塞东西。
- 当前状态：**已发布**。仓库 <https://github.com/HaloSunQAQ/gpu-cpu-tiers>，站点 <https://halosunqaq.github.io/gpu-cpu-tiers/>，npm `gpu-cpu-tiers@1.0.1`（2026-11-27 起界面统一写作「显卡」）。
- 上一轮工作区是 `Desktop\聊天助手\`，旧副本已不要（见 §9）。

## 二、做到哪了

| 项 | 状态 |
|---|---|
| 25 张表 × 统一版式 × 统一色标 | 完成，成品 `CPU-GPU-SoC_代际档位表_v2.xlsx`（66 KB） |
| 手机 SoC 按 8 家厂商拆表、按产品线分列 | 完成 |
| 国产显卡矩阵、游戏机行序、说明页口径 | 完成 |
| GitHub Pages 静态查询站 | 完成，`docs/`（查询 / 档位表 / 口径三个视图） |
| npm 包（`gpu-cpu-tiers` + CLI） | 完成，`lib/`，`npm test` 通过 |
| LICENSE（MIT + 数据 CC BY 4.0） | 完成 |
| 首次提交 | 完成（提交信息见 §8） |
| 推 GitHub / 开 Pages / `npm publish` | 仓库、Pages 已更新；npm 1.0.2 已 staged，待 2FA 批准 |
| 25 张表的完整海报（PNG） | 未做，只有 `posters/_probe` 里 4 张试渲染 |

## 三、目录地图

```
gpu-cpu-tiers/
├─ CPU-GPU-SoC_代际档位表_v2.xlsx      ← 成品。25 张数据表 + 说明，唯一的内容交付物
├─ CPU-GPU-SoC_代际档位表_v2.univer    ← 维护副本。改表改这个，再导出覆盖 xlsx
├─ README.md                           ← 对外说明：22 表清单、口径、来源、站点与 npm 用法
├─ HANDOFF.md                          ← 本文件
├─ package.json                        ← npm 包定义（files 只发 lib/ + README/LICENSE）
├─ LICENSE / LICENSE-DATA              ← 代码 MIT；整理数据 CC BY 4.0
├─ docs/                               ← GitHub Pages 站点（Pages 源：main /docs）
│   ├─ index.html / styles.css / app.js
│   ├─ data.js                         ← 脚本生成，勿手改（含 29 张表结构与 1249 个条目）
│   └─ preview-*.png
├─ lib/                                ← npm 包
│   ├─ index.js                        ← find / level / tierOf / format
│   ├─ cli.js                          ← npx gpu-cpu-tiers <型号>
│   └─ data.json                       ← 脚本生成，勿手改（条目 + 色标）
├─ data/                               ← 源数据（11 个文件，可公开）
├─ gen_v2/                             ← 16 表旧流水线的中间 JSON
├─ scripts/                            ← 生成脚本；主路径是 build_site_data.py
├─ posters/_probe/                     ← 4 张试渲染（已 gitignore）
├─ _crop.png                           ← 临时裁图（已 gitignore）
└─ _scratch/                           ← 370 个抓取缓存 / 31 MB，永远不要提交
```

## 四、两张「成品」的数据链

```
CPU-GPU-SoC_代际档位表_v2.xlsx
        │  python scripts/build_site_data.py
        ├─→ docs/data.js     ← 页面用（含表结构、脚注、单元格底色）
        └─→ lib/data.json    ← npm 包用（条目 + 档位色标）
```

站点与包的查询逻辑各有一份，互不依赖，改口径要两处一起改：

- `docs/app.js`：`levelHTML()`、`nearestRef()`、`matchScore()`
- `lib/index.js`：`explanationOf()`、`nearestRef()`、`matchScore()`

**工作表名里的「GPU」不改成「显卡」**：xlsx 与 .univer 的表名仍是 `桌面GPU·NVIDIA` 这一套，作为内部 id（.univer 是 SQLite + worktree changeset，改名风险大）。站点与 npm 包的显示名统一映射成 `桌面显卡·NVIDIA`，改显示只要动 `build_site_data.py` 的 `cn_label()`，别去改表名。

**手机 SoC 的 ruler 必须是 `cpu`**：它折算成 R23，和桌面 CPU 共用一条尺子；写成 `soc` 会让它退化成「不跟任何桌面型号比」。这一点踩过一次，见 §7。

## 五、五条不能破的口径

1. **左上角 = 最新 + 最强**：行自上而下由新到旧，列自左而右由强到弱，25 张表都适用。
2. **一张表只放一家厂商**（国产显卡例外：产品线少，合并成一张按年份排）。
3. **色标是绝对的，不按本表归一**：红色只代表绝对分 ≥32000；手机天花板 14160，所以手机表永远不该出现橙、红。
4. **手机列的「定位」看厂商对标，不看跑分**：麒麟 9 系被制裁后 5486 分仍在旗舰栏；高通每年把上代旗舰改名次旗舰；9070 XT 是 AMD 自述的错位竞争。
5. **手机分数 = Geekbench 6 多核 × 0.95 折算成 R23 等效**；游戏机 = 同规格桌面硬件映射，k ≈ 990 TS/TFLOPS，带 `~` 的是估算。

## 六、怎么继续改

### 改内容（加芯片、修分数、调档位）
> 2026-12 做过一次全校验：70 批子代理、198 条发现，终审后 51 条分数修正已落 xlsx；23 条结构改动（改名/换行/变体）仍未落，明细在 `data/verify/report.md`，改表前先看。
> 2026-12 的「2000 年大全」补档：专业卡 / 服务器 CPU 的调研 JSON 落在 `data/research/`，用 `scripts/merge_research.py` 合并进 `data/extra_sheets.json`，再用 `scripts/build_extra_sheets.py` 重建 5 张表；桌面/移动显卡老行用 `scripts/append_old_gpu_rows.py` 插到底部。不要手改 xlsx 里的这些新表。
> 2026-12 补 i5-14490F / i5-12490F 时是直接改 xlsx 的：openpyxl 往返已验证样式、合并、行高不变，`.univer` 没有同步。下次若从 `.univer` 导出，这两个型号会丢，记得先在 univer 里补上。
> 2026-12 的专业显卡 / 服务器 CPU 拆表是用 `scripts/build_extra_sheets.py` 直接写 xlsx 的：删掉了「桌面CPU·特邀嘉宾」和 Intel 表的「工作站 Pro」列，新增 5 张表。`.univer` 已明显落后，别再拿它当源。
1. 用 univer 类工具打开 `CPU-GPU-SoC_代际档位表_v2.univer`，别用 openpyxl 直接改 xlsx（版式会掉）。
2. `univer_export` 到 `_export_tmp.xlsx`，再 `Move-Item -Force` 覆盖成品。
3. `python scripts/build_site_data.py` → 同步 `docs/data.js` 与 `lib/data.json`。
4. `npm test` 与浏览器里各查三个型号，确认搜索、档位、桌面等效没跑偏。
5. 注意：**不要重跑 `scripts/` 里的 Python 流水线**，那条只到 16 表版本，会冲掉手改。

### 加手机芯片（每年更新）
1. 往 `data/soc.csv` 追加行，至少 `name,vendor,year,gb6_multi`。
2. `node scripts/soc_vendor_tiers.mjs` → `data/soc_vendor_tier_literal.txt`。
3. 按 literal 在 univer 里重写对应厂商表。
4. 厂商到档位的规则在 `soc_vendor_tiers.mjs` 的 `VENDORS` 表，新增厂商要补 `cols` 与 `tier()` 两处。

### 改站点
- 只改 `docs/*.html/css/js`，不需要构建；本地预览 `python -m http.server -d docs 8811`。
- **多语言是运行时翻译**：`docs/i18n.js` 把含中文的文本节点批量发给 Edge 的免 key 翻译接口，切回「中文」即恢复；不生成译文文件。先走微软，失败自动切 Google（`?mt=google` 可强制走 Google）；两个接口都失效时提示并回退中文。`?lang=en` 可直接分享英文页，`app.js` 的 `syncURL()` 负责保留这个参数。
- 不要手改 `docs/data.js`，下次生成会覆盖。

### 改 npm 包
- `lib/index.js` / `lib/cli.js` 可直接改；`lib/data.json` 由脚本生成。
- 改完 `npm test`，发版前按 §8 升 version。

## 七、踩过的坑（会再踩一次的都在这）

### Excel / Univer
- **univer 行列号 0-based，`getRange("B6")` 是 A1 记法**：混用会整表错一行。统一只用 A1 记法。
- **`setColumnWidth("B", 175)` 传列字母会静默失效**，要传列序号。
- 单元格必须 `setWrap(true)`，否则长型号会横溢到隔壁列。
- 导出覆盖时 WPS 常锁文件：先导出 `_export_tmp.xlsx` 再 `Move-Item -Force`，必要时关 WPS。
- PowerShell 读 UTF-8 中文会显示乱码（文件本身没问题）；`>` 重定向会写成 UTF-16。

### xlsx → 网页 / 包（`build_site_data.py`）
- **变体分隔符是「`/` + U+200B 零宽空格」**，不是普通 `/`，也不是纯 ZWSP。按 `/\u200b` 切，别按 `" / "` 切。
- 单元格是「名称行 + 分数行」交替；**纯数字型号**（GeForce 6600、Radeon 9550）会被误判成分数行，靠「下一行带 `~`」识别。
- **国产显卡的「无 Time Spy 成绩」列没有分数**，一行里用 `" / "` 并列的型号要拆成独立家族，不能当变体。
- **「游戏机·掌机」的数据从第 7 行开始**（比别的表多一行组头），否则会把列头当成数据行。
- 表格右侧常有整列空白（苹果 6 列只用 3 列），要按「有文字或有列头」裁尾列；**空底色不算使用**，否则裁不掉。
- 列头数组与单元格数组都按 0-based 对齐；早期版本错位一列，表现为「表头少一个、第一列没有头」。

### 站点
- `.results-head` 之类的 `display:flex` 会覆盖 `[hidden]`，全局要加 `[hidden]{display:none!important}`。
- 浏览器「强制深色 / auto dark」会把整页反色，必须给真正的 `prefers-color-scheme: dark` 主题 + `color-scheme: light dark`；否则色标会变黑块。
- 表头、行头、空单元格的底色都来自 xlsx；深色主题下空单元格不要写内联背景，交给 CSS。
- 站点是纯静态：`file://` 双击可能被某些浏览器拦 fetch，但数据已内联为 `data.js`，不依赖网络。

## 八、发布

### 已上线
- GitHub：<https://github.com/HaloSunQAQ/gpu-cpu-tiers>（public，`main`）
- Pages：<https://halosunqaq.github.io/gpu-cpu-tiers/>（源：main 分支 `/docs`）
- npm：<https://www.npmjs.com/package/gpu-cpu-tiers>（latest 1.0.1；1.0.2 已 staged，待批准）

### 发新版本
1. 改完内容、跑 `python scripts/build_site_data.py` + `npm test`。
2. `npm version patch`（或 minor / major），`git push`。
3. `npm stage publish`（staging 不需要 2FA），记下 stage id。
4. 到 <https://www.npmjs.com/settings/halosun/staged-packages> 点「批准」，用安全密钥完成 2FA。**CLI 的 `npm stage approve` 只认 TOTP，不认安全密钥**，所以本机走网页审批最省事。
5. 验证：`npm view gpu-cpu-tiers version`、`npx gpu-cpu-tiers 14900K`。

### 注意
- 账户已开 2FA（安全密钥/passkey，存在浏览器里），首次新包与每次批准都要过这个验证。
- 本机 `~/.npmrc` 里的 token 是 **stage-only** 粒度：只能 stage，不能直接 publish；别把它当万能发布 token。
- 不要把 token、`~/.npmrc`、`*.tgz` 提交进仓库。
- GitHub 凭据走系统 Git Credential Manager（账号 HaloSunQAQ），`git push` 直接可用。

## 九、遗留与清理建议

- `desktop\聊天助手\GPU-CPU代际档位表_v2\` 只剩同源 `.univer`，可删。
- `desktop\聊天助手\GPU-CPU代际档位表\` 是 v1 原表（5.6 MB），留作对照，不发布。
- `data/soc_vendor_spec*.json`、`soc_vendor_literal.txt` 是旧「按分数分档」口径，留作对照。
- 25 张表的完整海报没做。要做就用 LibreOffice 导出 PDF 再拆页，别手搓截图。
- `posters/_probe/`、`_crop.png`、`_scratch/`、`__pycache__/` 已在 `.gitignore`。

## 十、它是怎么变成现在这样的（决策史）

1. 起点是 `聊天助手\` 的 v1 表；审查发现 13 条问题，结论：**不在原表上打补丁，另建 v2**。
2. v2 第一版：按公司拆表、扩域、左下角 = 最新最强。
3. 用户纠正一：**「最强不一定是红色」→ 色标改成绝对分**。
4. 用户纠正二：**「最新最强放左上角」→ 全表行序翻转**。
5. 用户纠正三：**手机厂商分开**（一家一张 sheet）。
6. 用户纠正四：**「定位不从跑分来」** → 手机按厂商标定的产品线分列。
7. 收尾：国产显卡矩阵、游戏机行序、说明页同步、README 重写。
8. 2026-11-27：迁到 `项目助手\` 独立仓库；新增 GitHub Pages 查询站（1249 条目可搜、给「相当于桌面什么水平」）、npm 包与 CLI、MIT/CC BY 双许可。原「做成 DSH 插件」是用户口误，实际需求是静态查询页。

一句话总结给下一个人：**这张表的价值不在分数多准，而在「同一把尺子 + 同一套版式 + 每张表只看一家」——任何改动都不要破坏这三条。**
