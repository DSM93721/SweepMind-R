# SweepMind-R — 扫雷模型 SweepMind 的研究与证据库

> **SweepMind Research** — 研究成果、论文与可复现证据。模型代码在 [DSM93721/SweepMind-v17](https://github.com/DSM93721/SweepMind-v17)。

SweepMind 是一个「精确概率 + 约束闭包 + anytime-POMDP 规划 + 小 MLP 兜底」的混合扫雷 AI，
在 Minesweeper Arbiter 0.52.3 上实机验证。本仓库是**研究侧**：保存关键发现、决定性对照实验、
论文与全部可复现证据，与「模型代码侧」的 `SweepMind-v17` 互补。

> 🎮 **在线试玩**：[扫雷引擎（游戏引擎 + SweepMind AI · 实时概率 + 白话解释）](https://dsm93721.github.io/SweepMind-v17/play/) · 📺 [回放 Demo](https://dsm93721.github.io/SweepMind-v17/demo/)

## 本仓库有什么（目录导航）

| 路径 | 内容 |
|---|---|
| [README.md](README.md) | 本页：仓库总览 + 两个仓库的对应关系 |
| [docs/REPORT_zh.md](docs/REPORT_zh.md) | **研究报告（中文）**：决定性同盘对照 + 3BV/效率 + 信息论天花板 |
| [docs/REPORT_en.md](docs/REPORT_en.md) | Research report (English) |
| [docs/PAPER.md](docs/PAPER.md) | **论文**（formal research paper） |
| [docs/EVALUATION.md](docs/EVALUATION.md) | **终期评估**：外部检索坐标 + 水平评测 + 诚实边界 |
| [evidence/](evidence/) | 可复现证据：配对 McNemar 表、DavidNHill 逐盘结果、实验脚本、Arbiter 测试说明 |

## 两个仓库怎么分工（互通）

| | [SweepMind-R](https://github.com/DSM93721/SweepMind-R)（本仓库） | [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17) |
|---|---|---|
| 定位 | **研究 / 论文 / 证据** | **模型代码 / 可运行求解器** |
| 内容 | 报告、论文、配对数据、实验脚本、复现指南 | 求解器源码、bench、配置、Arbiter 实机驱动 |
| 谁看 | 想了解「为什么、结论是什么、怎么复现」 | 想「跑起来、改代码、做基准」 |
| 关键结论 | DavidNHill 逐盘配对：safe +2.17pp（显著）、zero 打平 | 求解器本体 + 基准成绩 |

## 一句话结论（TL;DR）

1. **世界排名（决定性证据）**：在同一 BoardHunter 语料上对 DavidNHill **原生 Java 求解器**做逐盘配对，
   `expert_rand_safe` DavidNHill 领先 **+2.17pp（McNemar p=0.008，显著）**；`expert_rand_zero` **真打平（p=0.50）**。
2. **胜率主线到头**：专家盘胜率天花板 ≈ 38–40%（信息论约束），剩余「差距」是框架级差异，8 条假说全部证伪。
3. **效率新发现**：NF 模式已 ≈3BV 高效；「选择性 chord」可比 NF 再省 ~4% 点击（效率 0.87→0.95），
   而「全插旗+全 chord」是负优化（+21%）。

详细见 [docs/REPORT_zh.md](docs/REPORT_zh.md) 与 [docs/PAPER.md](docs/PAPER.md)。

## 许可证

研究文本与证据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)；其中引用的 DavidNHill/Minesweeper 源码为 MIT（见 [NOTICE](NOTICE.md)）。
