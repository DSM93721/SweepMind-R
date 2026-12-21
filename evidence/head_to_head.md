# 决定性同盘对照证据（head_to_head）

本文件记录 DavidNHill 原生 Java 求解器 vs SweepMind 的逐盘配对证据链。

## 1. 复现验证

DavidNHill 原生 Java（`DavidNHill/Minesweeper` + asciibits harness，Temurin 21 JDK）在 SweepMind 的
BoardHunter 语料上复现出公开 benchmark 数字**逐盘一致**：

- expert_rand_safe：**383/1000 = 38.3%**（公开 38.3%）
- expert_rand_zero：**522/1000 = 52.2%**（公开 52.2%）

## 2. 逐盘配对 McNemar（`paired_mcnemar.py` 可复现）

| 样本 | DH | SW | DH独胜 | SW独胜 | 净差 | p |
|---|---:|---:|---:|---:|---:|---:|
| expert_rand_safe 4000 | 1524 | 1437 | 581 | 494 | +2.17pp | **0.008** |
| expert_rand_zero 1000 | 522 | 511 | 115 | 104 | +1.10pp | 0.499 |

## 3. 逐盘数据文件

- `dh_expert_rand_safe.txt` / `dh_expert_rand_zero.txt`：每行 `RESULT <board_id> <WON|LOST>`（1000/4000 盘）。
- SweepMind 逐盘结果：由 `bench\bench.py` 输出（jsonl，`board_id` 与语料行号对齐，可直接配对）。

## 4. 复现步骤

见 [README.md](README.md)「关键复现命令」。
