# -*- coding: utf-8 -*-
"""H-E test: is E[remaining 3BV] a better guess-value metric than E[cells opened]?

Replays real expert boards to reach guess states, then for each candidate cell
computes (a) expected cells opened (traditional) and (b) expected remaining 3BV
(NEW).  Compares both against the TRUE remaining 3BV of the actual mine layout.
"""
import sys, json, math, time
from pathlib import Path
import numpy as np

V17 = Path(r"C:\Users\benin\Documents\deepseek-harness\default-workspace\deliverables\Minesweep_AI_v17_release")
sys.path.insert(0, str(V17))
sys.path.insert(0, str(V17 / "bench"))

import sweep_solver as ss
from v11_belief import ExactBelief
from v12_4_pace import three_bv
from v6_engine import LEVELS, reveal, order_safe

import importlib.util
_spec = importlib.util.spec_from_file_location("benchmod", str(V17 / "bench" / "bench.py"))
benchmod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(benchmod)
load_text_corpus = benchmod.load_text_corpus
flood_reveal = benchmod.flood_reveal
CORPUS_DIR = benchmod.CORPUS_DIR

OFFS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

def remaining_3bv(grid, mine):
    """Min left-clicks to reveal all still-hidden non-mine cells."""
    R, C = grid.shape
    hidden = (grid == -2)
    cnt = np.zeros((R, C), np.int16)
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        cnt[r0a:r0b, c0a:c0b] += mine[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    zero = hidden & (~mine) & (cnt == 0)
    seen = np.zeros((R, C), bool); comps = 0
    zr, zc = np.nonzero(zero)
    for rr, cc in zip(zr.tolist(), zc.tolist()):
        if seen[rr, cc]: continue
        comps += 1; seen[rr, cc] = True; st = [(rr, cc)]
        while st:
            r, c = st.pop()
            for dr, dc in OFFS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and zero[nr, nc] and not seen[nr, nc]:
                    seen[nr, nc] = True; st.append((nr, nc))
    covered = zero.copy()
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        covered[r0a:r0b, c0a:c0b] |= zero[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    return int(comps + int((hidden & (~mine) & ~covered).sum()))

def expected_remaining_3bv(belief, grid, q, n=16, seed=0):
    """E[remaining 3BV | click q] over posterior worlds where q is safe."""
    rng = np.random.default_rng(seed)
    worlds = belief.sample_worlds(n, rng)
    tot = 0.0; cnt = 0
    for W in worlds:
        if W[q[0], q[1]]:
            continue  # q is a mine -> not conditioned (survival branch)
        g2 = grid.copy()
        flood_reveal(g2, W, q[0], q[1])
        tot += remaining_3bv(g2, W); cnt += 1
    return (tot / cnt) if cnt else None

def replay_to_guess_states(b, max_guesses=6):
    """Deterministic closure + pmin guessing; return (grid, mine, proven) at each guess."""
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    ss.set_spec(rows, cols, mines)
    mine = np.zeros((rows, cols), bool)
    for x, y in b["mine_points"]:
        mine[y, x] = True
    grid = np.full((rows, cols), -2, dtype=np.int8)
    flood_reveal(grid, mine, b["sy"], b["sx"])
    states = []
    target = rows * cols - mines
    while True:
        if int((grid != -2).sum()) >= target:
            break
        safe, proven, cons = ss.logic_state(grid)
        if isinstance(cons, str):
            break
        if safe:
            for q in order_safe(safe, grid):
                if grid[q] != -2: continue
                if mine[q]: return states, grid, mine
                flood_reveal(grid, mine, q[0], q[1])
            continue
        cs = ss.candidates(grid, proven)
        if not cs:
            break
        # snapshot guess state
        states.append((grid.copy(), set(proven), list(cs)))
        if len(states) >= max_guesses:
            break
        # guess the pmin cell (survival branch: pick a safe one if possible, else pmin)
        belief = ExactBelief(grid, proven, limit=400000, deadline=time.monotonic() + 4.0)
        q = min(cs, key=lambda c: belief.probs[c])
        if mine[q]:
            break  # this guess would die; stop snapshotting
        flood_reveal(grid, mine, q[0], q[1])
    return states, grid, mine

def main():
    n_boards = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    boards = load_text_corpus(CORPUS_DIR / "expert_rand_safe.txt")[:n_boards]
    pairs = []  # (true_remaining_after_cells_argmax, true_remaining_after_3bv_argmin)
    n_state = 0; n_tie = 0
    for bi, b in enumerate(boards):
        states, grid, mine = replay_to_guess_states(b, max_guesses=6)
        for (g, proven, cs) in states:
            if len(cs) < 2: continue
            belief = ExactBelief(g, proven, limit=400000, deadline=time.monotonic() + 4.0)
            # traditional: expected cells opened (flood_value_stats)
            fvs = belief.flood_value_stats(cs, n=16, seed=0)
            eopen = fvs['eopen']
            # NEW: expected remaining 3BV
            e3bv = np.zeros(len(cs), dtype=np.float64)
            for i, q in enumerate(cs):
                e3bv[i] = expected_remaining_3bv(belief, g, q, n=12, seed=0) or 1e9
            q_cells = cs[int(np.argmax(eopen))]
            q_3bv = cs[int(np.argmin(e3bv))]
            if q_cells == q_3bv:
                n_tie += 1
            # true remaining 3BV if we click each (using actual mine layout; skip if mine)
            def true_after(q):
                if mine[q[0], q[1]]:
                    return None
                g2 = g.copy(); flood_reveal(g2, mine, q[0], q[1])
                return remaining_3bv(g2, mine)
            ta = true_after(q_cells); tb = true_after(q_3bv)
            if ta is not None and tb is not None and ta != tb:
                pairs.append((ta, tb))
            n_state += 1
        if (bi + 1) % 10 == 0:
            print(f"board {bi+1}/{n_boards} states={n_state} diff_pairs={len(pairs)}", flush=True)
    print("=" * 70)
    print(f"guess states: {n_state}  same-choice: {n_tie}")
    if pairs:
        cells_better = sum(1 for a, b in pairs if a < b)   # cells-opened argmax -> lower remaining 3BV (better)
        bv_better   = sum(1 for a, b in pairs if b < a)    # 3BV argmin -> lower remaining 3BV (better)
        tie = len(pairs) - cells_better - bv_better
        import statistics
        d = [a - b for a, b in pairs]  # positive => cells-opened better; negative => 3BV better
        print(f"diff pairs: {len(pairs)}")
        print(f"  E[cells]-choice has lower true remaining 3BV: {cells_better}")
        print(f"  E[3bv]-choice  has lower true remaining 3BV: {bv_better}")
        print(f"  tied: {tie}")
        print(f"  mean(true_after_cells - true_after_3bv) = {statistics.mean(d):+.3f}  (positive => cells-opened metric better)")
        # paired sign test
        from math import comb
        n = cells_better + bv_better
        if n > 0:
            import math as m
            p = min(1.0, 2 * sum(comb(n, k) for k in range(min(cells_better, bv_better) + 1)) * 0.5 ** n)
            print(f"  two-sided sign-test p (cells vs 3bv metric) = {p:.4f}")
    else:
        print("no differing pairs")

if __name__ == "__main__":
    main()
