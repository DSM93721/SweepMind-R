# evidence — 可复现证据索引

本目录保存本研究报告的**全部可复现证据**：脚本、逐盘结果、harness 与测试指南。

| 文件 | 内容 | 如何复现 |
|---|---|---|
| `head_to_head.md` | 决定性同盘对照明细（383/522 复现 + 4000 盘 McNemar） | 见下 |
| `arbiter_test_guide.md` | 实机 Arbiter 测试指南 | 需要本机 Arbiter |
| `paired_mcnemar.py` | 逐盘配对 McNemar 分析脚本 | 见下 |
| `chord_strategy.py` | 选择性 chord 点击实测（NF/F朴素/F选择性） | 见下 |
| `chord_clicks.py` | chord-最优（贪心支配集）度量 | 见下 |
| `e3bv_fast.py` | E[3BV] 猜点信息量实验（证伪） | 见下 |
| `efficiency_baseline.py` | 3BV/效率基线 | 见下 |
| `davidnhill_harness/` | DavidNHill 原生 Java harness（Main.java + CorpusGameState.java + 编译脚本） | 见 head_to_head.md |
| `dh_expert_rand_safe.txt` / `dh_expert_rand_zero.txt` | DavidNHill 逐盘胜负（RESULT <i> WON/LOST） | 直接解析 |

## 关键复现命令（在 SweepMind-v17 仓库内）

```powershell
# 1. 离线基准（SweepMind 逐盘结果）
& python bench\bench.py --corpus expert_rand_safe --boards 4000 --workers 8 --mode nf --out out_safe

# 2. DavidNHill 原生 Java（本目录 davidnhill_harness 内）
#    前置：克隆 https://github.com/DavidNHill/Minesweeper 到 solvers/davidnhill，装 Temurin 21 JDK
#    编译并跑：得到 dh_expert_rand_safe.txt（383/1000）、dh_expert_rand_zero.txt（522/1000）

# 3. 配对 McNemar
& python paired_mcnemar.py   # 读 SW 与 DH 逐盘结果，输出 2x2 表 + 精确 p 值
```

## 数据来源声明

- BoardHunter 语料由 `corpus_generator.exe generate_random`（asciibits `minesweeper_solver` 的 BoardHunter，确定性种子）生成。
- DavidNHill 逐盘结果由 `DavidNHill/Minesweeper`（MIT）原生 Java 求解器产生，见 NOTICE。
- SweepMind 逐盘结果由 `SweepMind-v17`（MIT）产生。
