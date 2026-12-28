# SweepMind-R — SweepMind 扫雷模型的研究与证据

SweepMind 是一个混合扫雷 AI：精确概率、约束闭包、anytime-POMDP 规划与小型 MLP 兜底，在 Minesweeper Arbiter 0.52.3 上实机验证。研究侧保存关键发现、决定性对照实验、论文与全部可复现证据，与模型代码侧的 [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17) 互补。

在线试玩（浏览器直接运行）：[扫雷游戏引擎](https://dsm93721.github.io/SweepMind-v17/play/) · [回放 Demo](https://dsm93721.github.io/SweepMind-v17/demo/)

## 目录

| 路径 | 内容 |
|---|---|
| [docs/REPORT_zh.md](docs/REPORT_zh.md) | 中文研究报告：决定性同盘对照、3BV/效率、信息论上限 |
| [docs/REPORT_en.md](docs/REPORT_en.md) | 英文研究报告 |
| [docs/PAPER.md](docs/PAPER.md) | 论文 |
| [docs/EVALUATION.md](docs/EVALUATION.md) | 终期评估：外部检索坐标、水平评测与边界 |
| [evidence/](evidence/) | 配对 McNemar 表、DavidNHill 逐盘结果、实验脚本、Arbiter 测试说明 |

## 核心结论

1. 同盘对照：在 BoardHunter 同一语料上对 DavidNHill 原生 Java 求解器逐盘配对，`expert_rand_safe` 中 DavidNHill 领先 **+2.17pp**（McNemar p=0.008）；`expert_rand_zero` 双方打平（p=0.50）。
2. 胜率上限：专家盘胜率天花板约 38–40%（信息论约束）；safe 的 2.17pp 差距属于框架级差异，8 条假说全部证伪。
3. 效率：NF 模式已 ≈3BV 高效；选择性 chord 比 NF 再省约 4% 点击（效率 0.87→0.95），全插旗 + 全 chord 为负优化（+21%）。

详见 [REPORT_zh.md](docs/REPORT_zh.md) 与 [PAPER.md](docs/PAPER.md)。

## 两个仓库的分工

| | SweepMind-R | [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17) |
|---|---|---|
| 定位 | 研究、论文与证据 | 模型代码与可运行求解器 |
| 内容 | 报告、论文、配对数据、实验脚本、复现指南 | 求解器源码、bench、配置、Arbiter 实机驱动 |
| 适合 | 了解结论与复现路径 | 运行、改代码、做基准 |
| 关键结论 | DavidNHill 逐盘配对：safe +2.17pp（显著）、zero 打平 | 求解器本体与基准成绩 |

## 许可证

研究文本与证据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。引用的 DavidNHill/Minesweeper 源码采用 MIT，见 [NOTICE](NOTICE.md)。
