# -*- coding: utf-8 -*-
"""Optimized headless click-counting: guess decisions shared across strategies.

Key correction: NF already clicks ~3BV times (zero-regions flood in 1 click).
The guess state is IDENTICAL across strategies (deterministic closure reveals the
same cells), so we compute the guess cells ONCE and replay the three click strategies.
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

def board_mine(b):
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    mine = np.zeros((rows, cols), bool)
    for x, y in b["mine_points"]:
        mine[y, x] = True
    return mine

def hidden_neighbours(grid, r, c):
    rows, cols = grid.shape
    return [(rr, cc) for rr in range(max(0, r-1), min(rows, r+2)) for cc in range(max(0, c-1), min(cols, c+2))
            if (rr, cc) != (r, c) and grid[rr, cc] == -2]

def play(b, strategy, guess_seq):
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    ss.set_spec(rows, cols, mines)
    mine = board_mine(b)
    grid = np.full((rows, cols), -2, dtype=np.int8)
    flood_reveal(grid, mine, b["sy"], b["sx"])
    flags = set()
    left = right = middle = guess_n = 0
    target = rows * cols - mines
    gi = 0
    while True:
        if int((grid != -2).sum()) >= target:
            break
        safe, proven, cons = ss.logic_state(grid)
        if isinstance(cons, str):
            break
        proven_set = set(proven)
        if safe:
            if strategy == 'NF':
                for q in order_safe(safe, grid):
                    if grid[q] != -2: continue
                    if mine[q]: return None
                    flood_reveal(grid, mine, q[0], q[1]); left += 1
                continue
            # flag mines
            if strategy == 'F_naive':
                for q in sorted(proven_set):
                    if q not in flags:
                        flags.add(q); right += 1
            else:  # F_selective: flag only mines that complete a >=2-reveal number
                to_flag = set()
                for rr in range(rows):
                    for cc in range(cols):
                        v = int(grid[rr, cc])
                        if v <= 0: continue
                        hid = hidden_neighbours(grid, rr, cc)
                        flagged = [h for h in hid if h in flags]
                        unflagged = [h for h in hid if h not in flags]
                        prov_among = [h for h in unflagged if h in proven_set]
                        if len(flagged) + len(prov_among) == v and (len(unflagged) - len(prov_among)) >= 2:
                            to_flag.update(prov_among)
                for q in to_flag:
                    if q not in flags:
                        flags.add(q); right += 1
            # chord satisfied numbers (reveal >=2)
            chorded = True
            while chorded:
                chorded = False
                for rr in range(rows):
                    for cc in range(cols):
                        v = int(grid[rr, cc])
                        if v <= 0: continue
                        hid = hidden_neighbours(grid, rr, cc)
                        flagged = [h for h in hid if h in flags]
                        unflagged = [h for h in hid if h not in flags]
                        if len(flagged) == v and len(unflagged) >= 2:
                            middle += 1; chorded = True
                            for h in unflagged:
                                if mine[h[0], h[1]]:
                                    return None
                                flood_reveal(grid, mine, h[0], h[1])
                            break
                    if chorded: break
            # click remaining safe
            safe, proven, cons = ss.logic_state(grid)
            if isinstance(cons, str):
                break
            for q in order_safe(safe, grid):
                if grid[q] != -2: continue
                if mine[q]: return None
                flood_reveal(grid, mine, q[0], q[1]); left += 1
            continue
        cs = ss.candidates(grid, proven)
        if not cs:
            break
        q = guess_seq[gi] if gi < len(guess_seq) else cs[0]
        gi += 1
        left += 1; guess_n += 1
        if mine[q]:
            break
        flood_reveal(grid, mine, q[0], q[1])
    return dict(left=left, right=right, middle=middle, guess=guess_n, total=left + right + middle, won=int((grid != -2).sum() >= target))

def compute_guess_seq(b):
    """Run once (NF) to get the guess-cell sequence (shared across strategies)."""
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    ss.set_spec(rows, cols, mines)
    mine = board_mine(b)
    grid = np.full((rows, cols), -2, dtype=np.int8)
    flood_reveal(grid, mine, b["sy"], b["sx"])
    seq = []
    target = rows * cols - mines
    while True:
        if int((grid != -2).sum()) >= target: break
        safe, proven, cons = ss.logic_state(grid)
        if isinstance(cons, str): break
        if safe:
            for q in order_safe(safe, grid):
                if grid[q] != -2: continue
                if mine[q]: return seq
                flood_reveal(grid, mine, q[0], q[1])
            continue
        cs = ss.candidates(grid, proven)
        if not cs: break
        try:
            belief = ExactBelief(grid, proven, limit=400000, deadline=time.monotonic() + 1.0)
            q = min(cs, key=lambda c: belief.probs[c])
        except Exception:
            q = cs[0]
        seq.append(q)
        if mine[q]: break
        flood_reveal(grid, mine, q[0], q[1])
    return seq

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "expert_rand_safe"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    boards = load_text_corpus(CORPUS_DIR / (name + ".txt"))[:n]
    import statistics
    agg = {s: dict(total=[], left=[], right=[], middle=[], eff=[]) for s in ('NF', 'F_naive', 'F_selective')}
    bvs = []
    for bi, b in enumerate(boards):
        mine = board_mine(b); bv = three_bv(mine); bvs.append(bv)
        gseq = compute_guess_seq(b)
        for s in ('NF', 'F_naive', 'F_selective'):
            r = play(b, s, gseq)
            if r is None: continue
            agg[s]['total'].append(r['total']); agg[s]['left'].append(r['left'])
            agg[s]['right'].append(r['right']); agg[s]['middle'].append(r['middle'])
            agg[s]['eff'].append(bv / r['total'] if r['total'] > 0 else 0.0)
        if (bi + 1) % 25 == 0:
            print(f"board {bi+1}/{n}", flush=True)
    print("=" * 84)
    print(f"=== {name} (n={len(boards)})  3BV median {statistics.median(bvs):.0f} ===")
    for s in ('NF', 'F_naive', 'F_selective'):
        a = agg[s]
        if not a['total']:
            print(f"{s}: no data"); continue
        print(f"{s:12s} clicks median={statistics.median(a['total']):.0f} mean={statistics.mean(a['total']):.1f} "
              f"(L={statistics.median(a['left']):.0f} R={statistics.median(a['right']):.0f} M={statistics.median(a['middle']):.0f}) "
              f"eff median={statistics.median(a['eff']):.3f}")

if __name__ == "__main__":
    main()
