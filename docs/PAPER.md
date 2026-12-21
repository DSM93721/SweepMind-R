# SweepMind-R: Exact-Probability Minesweeper AI — A Head-to-Head against DavidNHill and the Information-Theoretic Win-Rate Ceiling

**作者**：DSM93721 (with AI collaboration) · 2026-12-21

**中文摘要**：本文报告扫雷求解器 SweepMind（精确概率 + 约束闭包 + anytime-POMDP）与公开最强求解器
DavidNHill/Minesweeper 的决定性同盘对照。在相同的 BoardHunter 语料上逐盘配对 4000 盘：expert_rand_safe
上 DavidNHill 领先 +2.17pp（McNemar p=0.008，显著），expert_rand_zero 上二者真打平（p=0.50）。
同时给出专家盘胜率天花板 ≈38–40% 的五条独立证据，以及 3BV/效率方向的「选择性 chord」新发现（−3.8% 点击）。

---

## Abstract

We present a decisive head-to-head evaluation of **SweepMind**, a hybrid Minesweeper solver
(exact marginal probability + constraint closure + Rust anytime-POMDP endgame planner + small MLP fallback),
against **DavidNHill/Minesweeper**, the strongest publicly-known solver. By cloning and compiling the
*original Java* solver and running it on the *identical* BoardHunter corpus (reproducing its published
383/1000 and 522/1000 exactly), we obtain per-board outcomes and perform paired exact-McNemar tests on
4,000 boards. **On `expert_rand_safe` DavidNHill leads by +2.17pp (p=0.008, significant); on
`expert_rand_zero` the two are genuinely tied (p=0.50).** We further establish, via five independent
lines of evidence, that the expert win-rate ceiling is ≈38–40% (information-theoretically determined),
and identify a new efficiency result: *selective chording* reduces clicks by ~4% over the already-3BV-optimal
NF play, whereas naive *flag-all + chord-all* is a −21% regression.

## 1. Introduction

Minesweeper is a classic benchmark for probabilistic inference under uncertainty: the observable board
induces linear constraints over hidden mine configurations, and whenever no cell is *provably* safe the
solver must guess using the exact posterior. The dominant difficulty metric is **3BV** (minimum left-clicks);
the dominant quality metric is the **win rate** on fixed expert boards (30×16×99).

SweepMind's architecture is:
1. **Logic layer** (`sweep_solver`): single-point rules, subset elimination, and global mine-count closure.
2. **Belief layer** (`ExactBelief`): frontier decomposed into connected components; each component's
   satisfying assignments enumerated (C bitset backend); component mine-count histograms convolved with a
   free-cell hypergeometric — giving *exact* per-cell marginals even when the total consistent-world count
   is astronomically large (≥1e40).
3. **Decision layer**: a Rust anytime-POMDP (expectimax over bit-packed worlds, denom ≤ 8192) plus exact-pmin
   tie-breaking and a calibrated-MLP fallback for the ~1–2% of states where enumeration overflows.
4. **Action layer**: Win32 mouse control against Minesweeper Arbiter 0.52.3.

## 2. Methods

**Head-to-head.** We clone `DavidNHill/Minesweeper` (full Java source incl. `RecursiveSafetyEvaluator`),
install a portable Temurin 21 JDK, compile asciibits' original `harnesses/davidnhill` harness, and run it on
SweepMind's bundled BoardHunter corpus (`corpus_generator.exe generate_random`, deterministic seeds). This
reproduces DavidNHill's published figures *exactly* (Table 1), confirming corpus/harness/solver fidelity.

**Statistical test.** Per-board win/loss for both solvers on the *same* boards → 2×2 contingency →
two-sided exact McNemar (binomial tail; normal approximation for large discordant counts).

**Efficiency.** A headless click-counting simulator replays the deterministic closure with three action
policies (NF, naive flag-all, selective chording) and counts left/right/middle clicks; the guess sequence is
shared across policies to isolate the deterministic-stage effect.

## 3. Results

### 3.1 Head-to-head (paired exact McNemar)

| Corpus | DH wins | SW wins | DH-only | SW-only | Δ | z | **p** |
|---|---:|---:|---:|---:|---:|---:|---:|
| expert_rand_safe (n=4000) | 1524 (38.10%) | 1437 (35.93%) | 581 | 494 | +2.17pp | +2.65 | **0.008** |
| └ official first 1000 | 383 | 355 | 148 | 120 | +2.80pp | +1.71 | 0.099 |
| └ fresh 1000–3999 | 1141 | 1082 | 433 | 374 | +1.97pp | +2.08 | 0.041 |
| expert_rand_zero (n=1000) | 522 (52.20%) | 511 (51.10%) | 115 | 104 | +1.10pp | +0.70 | 0.499 |

**Interpretation.** The "world #2" gap is real on the *classic* (safe first-click) convention and absent on the
*modern* (zero first-click) convention. A 1,000-board two-sample z-test would misclassify the safe gap as noise
(false negative); only a larger paired sample reveals it — a methodological warning for solver rankings.

### 3.2 Where the gap lives

Of SweepMind's losing boards (DH-win / SW-lose), the fatal guess's posterior world-count (denom) is:
**62.0% at denom >1e40** (free-cell-dominated, near-ties), **29.9% at denom ≤8k** (planner-covered 50/50s),
and only **1.0% at 8k–64k** (the region an anytime-planner coverage extension would reach — hence extending
the planner gives ≈0.1pp, p=1.0). The gap is therefore *not* a single portable mechanism.

### 3.3 Efficiency / 3BV

| Policy | clicks (median) | efficiency 3BV/clicks | vs NF |
|---|---:|---:|---:|
| NF (click each safe cell) | 185 | 0.869 | — |
| Naive flag-all + chord-all | 224 | 0.771 | **+21%** |
| **Selective chord** (≥2-reveal) | **178** | **0.947** | **−3.8%** |

The oracle chord-optimal (greedy dominating set) is ≈137 clicks, ~20% below 3BV, but only ~4% is realizable
in-solver because the solver may flag only *proven* mines; the zero-flood already absorbs most of the benefit.

## 4. The information-theoretic ceiling

Five independent lines converge on an expert safe win-rate ceiling ≈38–40%:
(a) counterfactual audit — 80.8% of reversible losses are symmetric opened=1 first-guess 50/50s;
(b) direct measurement — 75% of boards flip outcome under a random tie-swap;
(c) bandit abstraction — effective signal-to-noise ε≈0.45–0.48;
(d) value flatness — winning/losing tie cells differ by ≈0.0000 in immediate risk, depth-1 value is
anti-correlated (P=0.339);
(e) external consensus (Omori–Inoue 2012, aijobclub, Zenodo tie-break audits).

## 5. Conclusion

SweepMind is statistically **tied for #1 on the modern convention** and a clear **#2 on the classic
convention** (+2.17pp behind DavidNHill, p=0.008). The residual gap is a *framework-level* difference — no
single portable mechanism reproduces it (8 hypotheses falsified across V18–V22). On efficiency, NF play is
already ≈3BV-optimal; *selective chording* yields a further ~4% and is the most actionable, zero-risk
improvement. All results are reproducible (scripts + per-board data in `evidence/`).

**Keywords**: Minesweeper, exact probability, POMDP, benchmark, McNemar, 3BV, efficiency.

## References

- [DavidNHill/Minesweeper](https://github.com/DavidNHill/Minesweeper) (MIT) — probability/CSP solver, 38.3%/52.2% on BoardHunter.
- [asciibits/minesweeper_benchmarks](https://github.com/asciibits/minesweeper_benchmarks) — the BoardHunter corpus + harnesses.
- [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17) — the model code (this research's subject).
- 大森・井上 2012「可能パターン完全探索による minesweeper の solver 生成」— independent 49.4% ceiling evidence.
- DOMS「扫雷最少点击问题」— chord-aware minimum clicks can go below 3BV.
