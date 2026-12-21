# -*- coding: utf-8 -*-
"""Efficiency baseline: 3BV distribution of the corpus + chord-optimal lower bound.

3BV = min left-clicks (NF).  With flags+chords the true minimum can be BELOW 3BV
(the DOMS / Chord-Set result).  We compute 3BV exactly and a simple chord-lower-bound
to quantify the headroom beyond the traditional 3BV metric.
"""
import sys
from pathlib import Path
import numpy as np

V17 = Path(r"C:\Users\benin\Documents\deepseek-harness\default-workspace\deliverables\Minesweep_AI_v17_release")
sys.path.insert(0, str(V17))
sys.path.insert(0, str(V17 / "bench"))
import importlib.util
_spec = importlib.util.spec_from_file_location("benchmod", str(V17 / "bench" / "bench.py"))
benchmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(benchmod)
load_text_corpus = benchmod.load_text_corpus; flood_reveal = benchmod.flood_reveal; CORPUS_DIR = benchmod.CORPUS_DIR
from v12_4_pace import three_bv

OFFS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

def board_mine(b):
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    mine = np.zeros((rows, cols), bool)
    for x, y in b["mine_points"]:
        mine[y, x] = True
    return mine

def chord_lower_bound(mine):
    """Simple lower bound on clicks with flags+chords (DOMS-style seed+non-covered).

    Every chord is 1 click and reveals >=1 hidden cell; every flag is 1 click.
    A tight simple bound: clicks >= (# 3BV seeds that cannot be chord-revealed) + 1 per chord.
    We use a coarser, guaranteed bound: number of "openings" (zero-regions) is unavoidable
    (each needs a seed click or a chord that reveals it), so lower bound = openings.
    """
    # count zero-region openings (isolated zero components not touching the boundary)
    R, C = mine.shape
    cnt = np.zeros((R, C), np.int16)
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        cnt[r0a:r0b, c0a:c0b] += mine[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    zero = (~mine) & (cnt == 0)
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
    return comps  # openings (zero-region seeds) are a guaranteed lower bound on clicks

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "expert_rand_safe"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    boards = load_text_corpus(CORPUS_DIR / (name + ".txt"))[:n]
    bvs = []; openings = []
    for b in boards:
        mine = board_mine(b)
        bvs.append(three_bv(mine))
        openings.append(chord_lower_bound(mine))
    import statistics
    print(f"=== {name} (n={len(boards)}) ===")
    print(f"3BV: min={min(bvs)} median={statistics.median(bvs):.0f} mean={statistics.mean(bvs):.1f} max={max(bvs)}")
    print(f"openings (zero-region seeds, a guaranteed click lower bound): min={min(openings)} median={statistics.median(openings):.0f} mean={statistics.mean(openings):.1f} max={max(openings)}")
    # distribution
    import collections
    print("3BV quartiles:", [statistics.quantiles(bvs, n=4)[i] for i in range(3)])
    # headroom: 3BV vs openings
    print(f"3BV/openings ratio: mean={statistics.mean([a/b for a, b in zip(bvs, openings) if b]):.2f}")
    # target cells = 381 (expert); efficiency if clicking every cell = 3BV/381
    print(f"NF click-every-cell efficiency = 3BV/381 = mean {statistics.mean(bvs)/381:.3f}")

if __name__ == "__main__":
    main()
