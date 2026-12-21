# -*- coding: utf-8 -*-
"""H-E (fast): is E[3BV reduction] a better guess-value metric than E[cells opened]?

3BV reduction of clicking q = (revealed non-zero cells) + (1 if q is a zero seed).
cells opened = all revealed cells (overcounts zero interiors).
Both computed from exact-posterior sampling; compared against TRUE remaining 3BV.
"""
import sys, time
from pathlib import Path
import numpy as np

V17 = Path(r"C:\Users\benin\Documents\deepseek-harness\default-workspace\deliverables\Minesweep_AI_v17_release")
sys.path.insert(0, str(V17)); sys.path.insert(0, str(V17 / "bench"))
import importlib.util
_spec = importlib.util.spec_from_file_location("benchmod", str(V17 / "bench" / "bench.py"))
benchmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(benchmod)
load_text_corpus = benchmod.load_text_corpus; flood_reveal = benchmod.flood_reveal; CORPUS_DIR = benchmod.CORPUS_DIR
import sweep_solver as ss
from v11_belief import ExactBelief
from v12_4_pace import three_bv
from v6_engine import order_safe

OFFS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

def remaining_3bv(grid, mine):
    R, C = grid.shape
    hidden = (grid == -2)
    cnt = np.zeros((R, C), np.int16)
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        cnt[r0a:r0b, c0a:c0b] += mine[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    zero = hidden & (~mine) & (cnt == 0)
    seen = np.zeros((R, C), bool); comps = 0
    for rr, cc in zip(*np.nonzero(zero)):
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

def replay(b, max_guesses=8):
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    ss.set_spec(rows, cols, mines)
    mine = np.zeros((rows, cols), bool)
    for x, y in b["mine_points"]:
        mine[y, x] = True
    grid = np.full((rows, cols), -2, dtype=np.int8)
    flood_reveal(grid, mine, b["sy"], b["sx"])
    states = []
    target = rows * cols - mines
    while len(states) < max_guesses:
        if int((grid != -2).sum()) >= target: break
        safe, proven, cons = ss.logic_state(grid)
        if isinstance(cons, str): break
        if safe:
            for q in order_safe(safe, grid):
                if grid[q] != -2: continue
                if mine[q]: return states, grid, mine
                flood_reveal(grid, mine, q[0], q[1])
            continue
        cs = ss.candidates(grid, proven)
        if not cs: break
        states.append((grid.copy(), set(proven), list(cs)))
        belief = ExactBelief(grid, proven, limit=400000, deadline=time.monotonic() + 4.0)
        q = min(cs, key=lambda c: belief.probs[c])
        if mine[q]: break
        flood_reveal(grid, mine, q[0], q[1])
    return states, grid, mine

def e_cells_opened(belief, grid, q, n=16, seed=0):
    rng = np.random.default_rng(seed)
    worlds = belief.sample_worlds(n, rng)
    tot = 0.0; cnt = 0
    for W in worlds:
        if W[q[0], q[1]]: continue
        g2 = grid.copy(); flood_reveal(g2, W, q[0], q[1])
        tot += int(((grid == -2) & (g2 != -2)).sum()); cnt += 1
    return tot / cnt if cnt else 0.0

def e_3bv_reduction(belief, grid, q, n=16, seed=0):
    rng = np.random.default_rng(seed)
    worlds = belief.sample_worlds(n, rng)
    tot = 0.0; cnt = 0
    for W in worlds:
        if W[q[0], q[1]]: continue
        g2 = grid.copy(); flood_reveal(g2, W, q[0], q[1])
        rev = (grid == -2) & (g2 != -2)
        nonzero_revealed = int((rev & (g2 >= 1) & (g2 <= 8)).sum())
        is_zero = (g2[q[0], q[1]] == 0)
        tot += nonzero_revealed + (1 if is_zero else 0); cnt += 1
    return tot / cnt if cnt else 0.0

def true_remaining_after(grid, mine, q):
    if mine[q[0], q[1]]: return None
    g2 = grid.copy(); flood_reveal(g2, mine, q[0], q[1])
    return remaining_3bv(g2, mine)

def main():
    n_boards = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    boards = load_text_corpus(CORPUS_DIR / "expert_rand_safe.txt")[:n_boards]
    pairs_cells = pairs_bv = tie_outcome = n_state = 0
    t0 = time.perf_counter()
    for bi, b in enumerate(boards):
        states, grid, mine = replay(b, max_guesses=8)
        for (g, proven, cs) in states:
            if len(cs) < 2: continue
            belief = ExactBelief(g, proven, limit=400000, deadline=time.monotonic() + 4.0)
            eo = np.array([e_cells_opened(belief, g, q) for q in cs])
            eb = np.array([e_3bv_reduction(belief, g, q) for q in cs])
            q_cells = cs[int(np.argmax(eo))]
            q_bv = cs[int(np.argmax(eb))]
            ta = true_remaining_after(g, mine, q_cells)
            tb = true_remaining_after(g, mine, q_bv)
            n_state += 1
            if q_cells == q_bv: continue
            if ta is None or tb is None: continue
            if ta == tb:
                tie_outcome += 1; continue
            if ta < tb: pairs_cells += 1   # cells-opened choice -> lower remaining (better)
            else: pairs_bv += 1            # 3BV-reduction choice -> lower remaining (better)
        if (bi + 1) % 10 == 0:
            print(f"board {bi+1}/{n_boards} states={n_state} diff={pairs_cells+pairs_bv} tie={tie_outcome} t={time.perf_counter()-t0:.0f}s", flush=True)
    print("=" * 72)
    print(f"guess states={n_state}  same-choice={n_state - (pairs_cells+pairs_bv+tie_outcome) if False else 'n/a'}")
    print(f"differing-outcome pairs: cells-better={pairs_cells}  3bv-better={pairs_bv}  tied={tie_outcome}")
    n = pairs_cells + pairs_bv
    if n > 0:
        from math import comb
        p = min(1.0, 2 * sum(comb(n, k) for k in range(min(pairs_cells, pairs_bv) + 1)) * 0.5 ** n)
        print(f"sign-test (two-sided) p = {p:.4f}")
        print(f"P(3bv-metric chooses the more-efficient cell) = {pairs_bv}/{n} = {pairs_bv/n:.3f}")

if __name__ == "__main__":
    main()
