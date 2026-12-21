# SweepMind Research Report (English)

Date: 2026-12-21. Model code: [SweepMind-v17](https://github.com/DSM93721/SweepMind-v17).
Formal paper: [PAPER.md](PAPER.md). 中文版：[REPORT_zh.md](REPORT_zh.md).

## TL;DR

1. **World ranking (decisive)**: We reproduced DavidNHill's *original Java* solver on SweepMind's own
   BoardHunter corpus (383/1000 and 522/1000, matching the public benchmark exactly) and ran a paired
   exact-McNemar test: **`expert_rand_safe` DavidNHill +2.17pp (p=0.008, significant); `expert_rand_zero`
   tied (p=0.50).**
2. **Win-rate ceiling**: expert win rate is information-theoretically capped at ≈38–40%; 8 hypotheses
   (V18–V22) were falsified; the residual gap is framework-level, not a portable mechanism.
3. **Efficiency**: NF play is already ≈3BV-optimal; *selective chording* saves a further ~4% clicks
   (efficiency 0.87→0.95); naive flag-all+chord-all is a −21% regression.

## Model

`logic (constraint closure) → ExactBelief (exact marginals via component decomposition + free-cell
hypergeometric) → Rust anytime-POMDP (denom≤8192) + tie rules + calibrated-MLP fallback → Win32 action`.
ExactBelief gives *exact* marginals even at denom ≥1e40; the fallback fires on only ~1–2% of guesses.

## Head-to-head (paired McNemar)

| Corpus | DH | SW | DH-only | SW-only | Δ | p |
|---|---:|---:|---:|---:|---:|---:|
| expert_rand_safe n=4000 | 38.10% | 35.93% | 581 | 494 | +2.17pp | **0.008** |
| expert_rand_zero n=1000 | 52.20% | 51.10% | 115 | 104 | +1.10pp | 0.499 |

**Note**: a 1,000-board two-sample z-test would misread the safe gap as "not significant" (false negative);
only a larger paired sample reveals it. Rankings must use paired + adequate-N.

Gap attribution (SweepMind's fatal-guess denom): **62% >1e40**, 30% ≤8k, 1% 8k–64k.

## Efficiency (3BV)

| Policy | clicks (median) | efficiency | vs NF |
|---|---:|---:|---:|
| NF | 185 | 0.869 | — |
| Naive flag-all+chord-all | 224 | 0.771 | +21% |
| **Selective chord** | **178** | **0.947** | **−3.8%** |

Oracle chord-optimal ≈137 (≈20% below 3BV); ~4% realizable in-solver.

## Ceiling (five lines of evidence)

Counterfactual audit (80.8% symmetric 50/50) · 75% tie-swap flip rate · bandit ε≈0.45 · value flatness ·
external consensus (Omori–Inoue 2012 et al.).

## Reproducibility

All scripts and per-board data are under [`evidence/`](../evidence/). Live Arbiter testing instructions are in
[`evidence/arbiter_test_guide.md`](../evidence/arbiter_test_guide.md).
