# SweepMind 研究报告（决定性证据版）

日期：2026-12-21。作者：DSM93721 与 AI 协作。模型代码见 [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17)。

---

## 摘要

SweepMind 是一个「精确概率推理 + 约束闭包 + Rust anytime-POMDP 残局规划 + 小 MLP 兜底」的混合扫雷求解器。
本报告给出三个**决定性**结论：

1. **世界排名**：首次在本机复现 DavidNHill **原生 Java 求解器**（`DavidNHill/Minesweeper`）的公开成绩
   （expert_rand_safe 383/1000、expert_rand_zero 522/1000，与 benchmark 逐盘完全一致），并在**同一份 BoardHunter 语料**上
   做逐盘配对 McNemar：`expert_rand_safe` DavidNHill 领先 **+2.17pp（p=0.008，显著）**；`expert_rand_zero`
   **真打平（p=0.50）**。
2. **胜率主线到头**：专家盘（30×16×99）胜率天花板 ≈ **38–40%**，由信息论约束决定（~60% 负局是天文 denom 的
   对称 50/50）；8 条「学习/深值/平局/机制」假说（V18–V22）全部证伪，剩余差距是「框架级」而非可移植机制。
3. **效率新发现**：NF 模式已 ≈3BV 高效；「选择性 chord」（只旗促成 ≥2 翻格的雷、只 chord 翻 ≥2 格的数）
   可比 NF 再省 **~4%** 点击（效率 0.87→0.95），而朴素「全插旗+全 chord」是**负优化（+21%）**。

---

## 1. 模型架构

```
[感知] Arbiter 窗口 BitBlt → classify_board → int8 grid（-2=隐藏, 0..8=数字）
  ↓
[逻辑] sweep_solver.logic_state：单点规则 + 子集消去 + 全局雷数闭包 → safe / proven 雷 / 约束
  ↓
[信念] v11_belief.ExactBelief：约束按连通分量分解 → 每分量 DFS/C 枚举 → 分量雷数直方图 × 自由格超几何
        → 每个候选格的精确边际雷概率 probs + 一致世界数 denom
  ↓
[决策] v15_planner（Rust anytime-POMDP，denom≤8192 时精确 expectimax）
        + v13/v14 平局规则 + 校准 MLP 兜底（枚举超限时）
  ↓
[动作] Win32 鼠标：左键 / 右键旗 / 中键 chord；wait_change 稳定帧 → 新 grid → 循环
```

关键点：`ExactBelief` 通过**分量分解 + 自由格超几何解析式**，即使在 denom 高达 1e90 的猜点也能给出**精确**边际概率；
仅在单个分量 >40 万赋值时回退校准 MLP（实测只占 ~0.8–2.4% 猜点）。

---

## 2. 决定性同盘对照（vs DavidNHill 原生 Java）

### 2.1 复现验证（口径一致）

| 语料 | DavidNHill 本轮实测 | 公开 benchmark | 判定 |
|---|---:|---:|---|
| expert_rand_safe (1000) | **383 = 38.3%** | 383 = 38.3% | 完全一致 |
| expert_rand_zero (1000) | **522 = 52.2%** | 522 = 52.2% | 完全一致 |

方法：克隆 `DavidNHill/Minesweeper` 完整 Java 源码，装便携 Temurin 21 JDK，用 benchmark 作者 asciibits 的
`harnesses/davidnhill` 原版 harness 编译，在 SweepMind 自带的同一份 BoardHunter 语料上跑出逐盘胜负。

### 2.2 逐盘配对 McNemar（4000 盘 safe，前 1000 盘 = 官方语料）

| 样本 | DH 胜 | SW 胜 | DH独胜 | SW独胜 | 净差 | z | **McNemar p** |
|---|---:|---:|---:|---:|---:|---:|---:|
| expert_rand_safe FULL 4000 | 1524 (38.10%) | 1437 (35.93%) | 581 | 494 | +87 (+2.17pp) | +2.65 | **0.008** |
| └ 官方前 1000 | 383 | 355 | 148 | 120 | +28 | +1.71 | 0.099 |
| └ 新鲜 1000–3999 | 1141 | 1082 | 433 | 374 | +59 | +2.08 | 0.041 |
| expert_rand_zero 1000 | 522 (52.20%) | 511 (51.10%) | 115 | 104 | +11 (+1.10pp) | +0.70 | 0.499 |

**结论**：
- **classic（safe 首击）约定：DavidNHill 是第一**，比 SweepMind 高 +2.17pp（显著）。
- **modern（zero 首击）约定：SweepMind 与 DavidNHill 并列第一**（真打平）。

> 方法论提示：1000 盘两样本 z 检验会把 +2.3pp 判成「不显著」（假阴性）；只有 4000 盘逐盘配对才能揭示真实差距。
> 这提醒：**「世界第一」必须用逐盘配对 + 足够样本**，不能只看点估计。

### 2.3 差距归因（SW 失败盘致命一猜 denom 分布，4000 盘）

| denom 桶 | 盘数 | 占比 |
|---|---:|---:|
| >1e40（自由格主导） | 360 | **62.0%** |
| ≤8k（规划器已覆盖） | 174 | 29.9% |
| 1e9–1e40 | 27 | 4.6% |
| 64k–1e9 | 13 | 2.2% |
| 8k–64k（可扩规划器） | 6 | 1.0% |
| fallback | 1 | 0.2% |

---

## 3. 3BV / 效率研究（新发现 + 修正）

### 3.1 效率基线（1000 盘）

| 量 | 值 |
|---|---:|
| 3BV（NF 最少左键）median | 172 |
| NF 实际点击（含必要猜点）median | 185 |
| NF 效率（3BV/clicks） | ~0.87 |

> 修正：NF 模式**不是**「点每个格 381 次」——零区洪泛使每个零区只算 1 击（种子），所以 NF 已 ≈3BV 高效。

### 3.2 选择性 chord（headless 实测，150 盘）

| 策略 | 点击数 median | 效率 median | vs NF |
|---|---:|---:|---:|
| NF（点每格） | 185 | 0.869 | — |
| F 朴素「全插旗+全 chord」 | 224 | 0.771 | **+21%（更差）** |
| **F 选择性 chord** | **178** | **0.947** | **−3.8%（更优）** |

chord 理论最优（oracle 贪心支配集）≈ **137（比 3BV 低 ~20%）**，但求解器内只能兑现 ~4%
（受「只能旗已证雷」约束；其余被零区洪泛消化）。

**效率结论**：正确动作是「把 F 模式的 flag-all 换成选择性 chord，白拿 ~4% 点击/时间」，零风险、不影响胜率。

---

## 4. 已证伪路线清单（6 天 22 版 + 多轮）

| 路线 | 判定 |
|---|---|
| 概率引擎精度（BoxBelief 替代 fallback） | 证伪（fallback 仅 0.8–2.4% 猜点） |
| 深度值判别（深度-1/2、MC、MCTS、价值蒸馏） | 证伪（价值平坦 + 反相关） |
| 平局格胜率分类器（监督学习） | 证伪（5 折 AUC 0.513） |
| 权重自适应 / 睡眠训练 / 环境上下文 | 证伪 |
| LLM-as-teacher | 证伪（盲测 2/11） |
| 50/50 绕开 / 熵最大化 / 次级安全 / progress | 证伪（V18 移植中性/负） |
| 规划器覆盖扩展（cap 8192→65536） | 证伪（+0.1pp，McNemar p=1.0） |
| off-edge 孤立自由格 tie | 证伪（+0.10pp） |
| 对称差推导（findBalance） | **保留（零风险 +0.5pp，方向正、0 错误）** |

---

## 5. 信息论天花板（五条独立证据）

1. 反事实审计：644 负局中 151 可翻盘，80.8% 是 opened=1 对称开局、7.3% 终局 50/50；可学 headroom 仅 +1.4pp。
2. 直接测量：40 盘固定 seed 仅换平局随机，75% 的盘胜负翻转。
3. Bandit 反推：扫雷有效信噪比 ε≈0.45–0.48（近纯随机 0.5）。
4. 深度值平坦：翻转盘「赢格 p 与 pmin 之差」中位 0.0000；深度-1 判别 P=0.339（反相关）。
5. 外部独立确认：大森・井上 2012（完全枚举 49.4%）、aijobclub、Zenodo 决策级审计。

**命题（可证伪）**：标准 expert（30×16×99，safe 首击）任何「只用公开棋盘信息」的求解器，
期望胜率上界 ≈ 40%，超过 ~38% 后每 1pp 都需「深度 ≥2 精确价值」，而该价值在算力上不可行、信息论上不可判别。

---

## 6. 实机 Arbiter 测试

Minesweeper Arbiter 0.52.3（MIT）实机播放入口为 `v17_player.py`（模型代码侧）。要点：

```powershell
# 前置：本机运行 Minesweeper Arbiter 0.52.3，窗口类 TMain；首击安全（opening=arbiter）
& python v17_player.py --run-dir live_out --config cfg_v17_nf_expert.json --plan "expert:20"
# 输出：live_out/events.jsonl（逐动作）、status.json、games/*.png（每局截图）
```

离线固定棋盘基准（不需要 Arbiter）：

```powershell
& python bench\bench.py --corpus expert_rand_safe --boards 1000 --workers 4 --mode nf
& python bench\verify_v17_runtime.py   # 应输出 Rust planner ready
```

---

## 7. 结论与诚实边界

1. **世界排名确定答案**：zero 约定并列第一；safe 约定 DavidNHill 以 +2.17pp（显著）居首。
2. 这 2.17pp 不是任何单一可移植机制（自由格平局、规划器覆盖、熵/次级安全/50-50、深度值、学习型），
   是「概率引擎 + 决策框架」的框架级差异。
3. 要追平只剩「完整复刻 DavidNHill 决策框架（Java→Python 全量重写 + 逐盘审计）」，是工程重写，性价比低。
4. 效率方向：NF 已 ≈3BV 高效；「选择性 chord」可再省 ~4%，是当前最可实现、零风险的优化。
5. 所有数字均可复现：证据、脚本、逐盘结果见 [evidence/](../evidence/)。

---

## 附录：证据清单

- `evidence/head_to_head.md` — 决定性同盘对照明细
- `evidence/paired_mcnemar.py` — 配对 McNemar 脚本
- `evidence/davidnhill_harness/` — DavidNHill 原生 Java harness（复现 383/522）
- `evidence/dh_expert_rand_safe.txt` / `dh_expert_rand_zero.txt` — DavidNHill 逐盘结果
- `evidence/chord_strategy.py` — 选择性 chord 实测脚本
- `evidence/chord_clicks.py` — chord-最优（贪心支配集）度量
- `evidence/e3bv_fast.py` — E[3BV] 猜点信息量实验（证伪）
- `evidence/arbiter_test_guide.md` — 实机测试说明
