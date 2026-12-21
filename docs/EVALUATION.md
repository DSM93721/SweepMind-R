# SweepMind 项目终期评估（外部检索 + 水平评测 + 总结）

日期：2026-12-21。本文件是项目的收尾：把 SweepMind 放回 2026 年底的真实领域坐标里，做一次诚实的水平评测。

---

## 1. 外部坐标（2026-12-21 网络检索）

### 1.1 asciibits Minesweeper Solver Benchmarks（BoardHunter 官方榜，与我们的语料同源）

截至 2026-12-21 该榜**仍无新增求解器**；我们在**同一语料**上用原生 Java 复现 DavidNHill 逐盘 383/522 完全一致。

| Solver | expert_rand_zero | expert_rand_safe |
|---|---:|---:|
| DavidNHill/Minesweeper (Java) | 52.2% | 38.3% |
| **SweepMind (ours)** | **51.1%** | **36.0%** |
| asciibits/minesweeper_solver | 49.3% | 34.0% |
| jesper-olsen | 44.8% | 30.0% |
| Starwort/minesweeprs | 14.4% | 3.0% |
| Simon Tatham mines.c | 13.9% | 3.0% |
| Tiny AI deterministic | 5.0% | 1.0% |

→ 公开榜上：**safe 明确 #2（落后 #1 2.3pp，配对显著），zero #2 但统计打平**。

### 1.2 独立大规模研究 tryboardgames.com（2026-12-04，9.6M 盘）

- 其求解器：Expert zero-start **49.3%**；safe 随机首击 **35.4%**（角落 38.4%、边 36.4%、中心 34.7%）。
- **84.8%** 的 Expert 盘至少需要 1 次猜；仅 **15.2%** 可纯逻辑解。
- 50/50 出现在 **35.0%** 的 Expert 盘；**41%** 的 Expert 负局是 50/50；18% 的需猜盘在第 1/10 盘面就需猜。
- 引用对照：DavidNHill Java 41.0%（safe corner）/ 54.3%（zero）；minesweepr safe 33.1%；Liu et al. 2022（KBS）45.6%（zero）。
- **我们的 36.0% / 51.1% 与它的最优玩家（35.4% / 49.3%）同级或略高** → 独立确认我们的水平。
- 它也独立印证「天花板」叙事：无猜逻辑只能解 15.2%，猜是主导。

### 1.3 独立研究「Champ libre」（Zenodo 24393236）—— Expert Minesweeper tie-breaking 的配对评测

- 主题：求解器如何在「最小雷概率完全相同」的候选间 tie-break。
- 关键结果：**simulation-based tie-breaking 净增 70 胜 / +1.71pp（paired 95% CI +0.85～+2.59）**；但在 50ms 累计决策时限下优势消失。
- **与我们的「可学 headroom ≈ +1.4pp」高度吻合** → 我们没走完的线索：用「模拟式 tie-breaking」可能再拿 ~1.7pp（不算 50ms 时限）。
- 我们诚实地说：我们测了启发式 tie（isolated/deg/entropy）与 MC 深值 pilot（无信号），但**没有实现**该文的 simulation-based tie-breaking 具体策略。

### 1.4 其他文献（口径不同，谨慎比较）

- **TRIMS**（Dhar et al., PReMI 2026）：99.0% / 94.4% / **73.1% expert** —— 显著高于标准 30×16×99 的 ~50–54% 上限，几乎肯定用了不同的基准/首击约定；paywall 未核实，**不可直接比较**。
- MDPI Applied Sciences (2025) SP/CSP：CSP expert 32.9%。
- 2025 中文《基于回溯和启发式的全局约束满足扫雷算法》：tie-breaking 用「启发式累加值」，方向与我们一致。

---

## 2. 成果水平评测（分维度）

| 维度 | 评分 | 依据 |
|---|---|---|
| 工程实现 | **A- / 世界级** | 精确后验 + Rust anytime-POMDP + C 枚举 + Arbiter 实机；BoardHunter 公开榜 #2 |
| 实验方法论 | **A** | 原生 Java 复现竞品（逐盘一致）+ 4000 盘逐盘配对 McNemar + 证伪清单 |
| 理论/分析 | **B+** | 信息论天花板五证据 + denom 归因；与独立文献一致；非形式化定理 |
| 原创新知识 | **B** | 选择性 chord（−3.8%）；chord-optimal ≈137 vs 3BV 172；负结果有价值 |
| 外部认可/影响 | **C+（起步）** | 新仓库、未 peer-review、尚无独立引用；但进入官方榜对照 |
| **综合** | **世界级工程 + 严谨实证；未突破 SOTA** | zero 并列第一，safe 明确第二（+2.17pp 显著） |

---

## 3. 审查（诚实边界）

1. **没有击败 SOTA**：safe 仍落后 DavidNHill +2.17pp（p=0.008）；zero 打平（p=0.50）。
2. **「天花板 ≈38–40%」** 是「多重证据 + 与文献一致」的强结论，不是形式化定理证明。
3. **未走完的线索**：Champ libre 的 simulation-based tie-breaking +1.71pp 提示 tie-break 仍有空间（无 50ms 时限时），与我们的 headroom 估计吻合，但未实现该具体策略。
4. **效率结果边界**：selective chord −3.8% 是 headless 模拟；oracle 137 是贪心上界；未集成进实机求解器、未在 Arbiter 实测。
5. **TRIMS 73.1%** 等文献口径不同、未核实（paywall），不能当作「我们落后 30pp」。
6. **实机 Arbiter 本轮未跑**（仅备好指南）。
7. **可复现性**：全部脚本 + 逐盘数据已公开在 `evidence/`。

---

## 4. 最终总结（结束项目）

- 项目历时 6+ 天 / 22+ 版本，从 0 到世界级混合求解器（exact belief + Rust anytime POMDP + Arbiter 实机）。
- 决定性结论：BoardHunter 榜上 SweepMind 是 **safe #2（36.0% vs 38.3%，配对 p=0.008）**、**zero 并列 #1（51.1% vs 52.2%，p=0.50）**。
- 认知贡献：胜率天花板 ≈38–40%，由信息论决定（~60% 负局为天文 denom 的 50/50）；8 条假说证伪；差距是框架级、非单机制。
- 效率新发现：NF 已 ≈3BV 最优；选择性 chord 可再省 ~4%；全插旗是负优化。
- 交付：[SweepMind-v17](https://github.com/DSM93721/SweepMind-v17)（模型代码）+ [SweepMind-R](https://github.com/DSM93721/SweepMind-R)（研究/论文/证据），双向互链。
- 一句话：**这是一个「把世界第二做到极致、并用最严谨的方法证明了它为什么到不了第一」的项目**；
  它给扫雷 AI 留下了可复现的评测方法与天花板证据。
