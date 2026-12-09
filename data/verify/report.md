# 数据校验报告（2026-12）

- 校验条目：1185 条 / 25 张表
- 校验批次：70 批（并行子代理）
- 发现：198 条（high 88 / medium 90 / low 20）
- 终审：apply 74 条，其中单一分数修正 51 条；结构改动 23 条待人工处理

## 分表发现数

- 移动CPU·Intel: 28
- 桌面CPU·Intel: 24
- 桌面CPU·AMD: 18
- 移动CPU·AMD: 15
- 桌面GPU·AMD: 13
- 移动GPU·NVIDIA: 13
- 手机SoC·联发科: 10
- 服务器CPU·Intel: 10
- 桌面GPU·NVIDIA: 10
- 服务器CPU·AMD: 9
- 移动GPU·AMD: 9
- 专业显卡·AMD: 6
- 专业显卡·NVIDIA: 5
- 手机SoC·苹果: 5
- 手机SoC·高通: 5
- 移动GPU·Intel: 5
- 手机SoC·华为: 3
- 专业显卡·Intel: 2
- 手机SoC·谷歌: 2
- 桌面GPU·Intel: 2
- 桌面GPU·国产: 2
- 手机SoC·小米: 1
- 游戏机·掌机: 1

## 结构改动待处理

- 手机SoC·谷歌 · Tensor G2 · row → 2022 · 1 颗
- 服务器CPU·AMD · EPYC 9375F · row → EPYC Turin (Zen 5)
- 服务器CPU·AMD · EPYC 9335 · row → EPYC Turin (Zen 5)
- 服务器CPU·AMD · EPYC 7J13 · col → 旗舰
- 桌面CPU·AMD · R7 7800X · variant → R7 7800X3D（17762）
- 桌面CPU·AMD · R5 5500 · variant → GT = 10700
- 桌面CPU·AMD · R7 5600X3D · name → R5 5600X3D
- 桌面CPU·Intel · Core 5 120F · row → 2025 · Raptor Lake（Core 系列，LGA-1700）
- 桌面CPU·Intel · i9-10900 · variant → 13293
- 桌面CPU·Intel · Processor N150 · row → 2025 · Twin Lake
- 桌面CPU·Intel · i7-8705G · row → 2018 · Kaby Lake G
- 桌面GPU·NVIDIA · 9800 GT · col → 60
- 移动CPU·AMD · R7 6800H · variant → 13000
- 移动CPU·AMD · R7 7435HS · row → 2023 · Zen 3+（Rembrandt 刷新）
- 移动CPU·AMD · R5 7535U · row → 2023 · Zen 3+（Rembrandt 刷新）
- 移动CPU·AMD · R7 5700U · row → 2021 · Zen 2
- 移动CPU·AMD · R3 7320U · row → 2022 · Zen 2
- 移动CPU·Intel · Ultra 5 135U · variant → H（Ultra 5 135H）= 11876
- 移动GPU·AMD · RX 7600M · variant → XT: 9856
- 移动GPU·AMD · RX 7600M · variant → XT: 9856
- 移动GPU·Intel · Iris Xe MAX (DG1, 移动独显) · variant → variants = []
- 移动GPU·NVIDIA · RTX 2060 · variant → Max Q: 5638
- 移动GPU·NVIDIA · GTX 1050 · variant → Max Q 1615

## 口径说明

- 手机 SoC：优先极客湾 SOCPK/Geekerwan 的 Geekbench 6 多核，×0.95 折算 R23 等效。
- 桌面/移动 CPU：Cinebench R23 多核；显卡：3DMark Time Spy Graphics；极客湾没有这些品类的公开天梯，改用 CPU-Monkey / TechPowerUp / Notebookcheck / TopCPU 交叉。
- 2000–2015 的老硬件多数没有现代基准，修正仍属估算；报告只列有来源的差异。
