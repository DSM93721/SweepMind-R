# -*- coding: utf-8 -*-
"""Chord-optimal click count (greedy dominating set), a metric BELOW 3BV.

Strategy (oracle, full layout known):
  1. seed every zero region (each seed floods the region + boundary)  -> seeds clicks
  2. "isolated numbers" = numbers not adjacent to any zero (the NF 3BV burden)
     greedily chord them (dominating set): repeatedly chord the isolated number
     that reveals the most still-hidden isolated neighbours; flag the mines it needs.
  3. clicks = seeds + flags + chords
This is an UPPER bound on the true chord minimum and typically lands BELOW 3BV,
quantifying how far chords can push below the traditional NF metric.
"""
import sys
from pathlib import Path
import numpy as np

V17 = Path(r"C:\Users\benin\Documents\deepseek-harness\default-workspace\deliverables\Minesweep_AI_v17_release")
sys.path.insert(0, str(V17)); sys.path.insert(0, str(V17 / "bench"))
import importlib.util
_spec = importlib.util.spec_from_file_location("benchmod", str(V17 / "bench" / "bench.py"))
benchmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(benchmod)
load_text_corpus = benchmod.load_text_corpus; CORPUS_DIR = benchmod.CORPUS_DIR
from v12_4_pace import three_bv

OFFS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

def board_mine(b):
    rows, cols, mines = b["rows"], b["cols"], b["mines"]
    mine = np.zeros((rows, cols), bool)
    for x, y in b["mine_points"]:
        mine[y, x] = True
    return mine

def chord_clicks_greedy(mine):
    R, C = mine.shape
    cnt = np.zeros((R, C), np.int16)
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        cnt[r0a:r0b, c0a:c0b] += mine[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    safe = ~mine
    zero = safe & (cnt == 0)
    number = safe & (cnt > 0)

    # 1. zero regions (seeds)
    seen = np.zeros((R, C), bool); seeds = 0
    for rr, cc in zip(*np.nonzero(zero)):
        if seen[rr, cc]: continue
        seeds += 1; seen[rr, cc] = True; st = [(rr, cc)]
        while st:
            r, c = st.pop()
            for dr, dc in OFFS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and zero[nr, nc] and not seen[nr, nc]:
                    seen[nr, nc] = True; st.append((nr, nc))

    # numbers adjacent to a zero are already revealed (boundary); the rest are "isolated"
    adj_zero = np.zeros((R, C), bool)
    for dr, dc in OFFS:
        r0a, r0b = max(0, dr), min(R, R + dr); c0a, c0b = max(0, dc), min(C, C + dc)
        adj_zero[r0a:r0b, c0a:c0b] |= zero[r0a - dr:r0b - dr, c0a - dc:c0b - dc]
    isolated = number & ~adj_zero   # the NF "159"-style burden

    # 2. greedy dominating set over isolated numbers
    iso_list = list(zip(*np.nonzero(isolated)))
    iso_set = set(iso_list)
    # neighbour map among isolated numbers
    nbr = {}
    for (r, c) in iso_list:
        s = set()
        for dr, dc in OFFS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and isolated[nr, nc]:
                s.add((nr, nc))
        nbr[(r, c)] = s
    remaining = set(iso_list)
    chords = 0
    flagged = set()
    while remaining:
        # pick the isolated number that covers the most remaining isolated numbers
        best = max(remaining, key=lambda q: len(nbr[q] & remaining))
        chords += 1
        # flag this number's adjacent mines
        r, c = best
        for dr, dc in OFFS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and mine[nr, nc]:
                flagged.add((nr, nc))
        # chording reveals best + its isolated neighbours
        to_remove = {best} | (nbr[best] & remaining)
        remaining -= to_remove
    return seeds + len(flagged) + chords, dict(seeds=seeds, flags=len(flagged), chords=chords)

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "expert_rand_safe"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    boards = load_text_corpus(CORPUS_DIR / (name + ".txt"))[:n]
    bv = []; cc = []
    for b in boards:
        mine = board_mine(b)
        bv.append(three_bv(mine))
        cc.append(chord_clicks_greedy(mine)[0])
    import statistics
    print(f"=== {name} (n={len(boards)}) ===")
    print(f"3BV (NF min):        median={statistics.median(bv):.0f}  mean={statistics.mean(bv):.1f}")
    print(f"chord-clicks greedy: median={statistics.median(cc):.0f}  mean={statistics.mean(cc):.1f}")
    saving = [a - b for a, b in zip(bv, cc)]
    pos = sum(1 for s in saving if s > 0)
    print(f"chord saving:        median={statistics.median(saving):.0f}  mean={statistics.mean(saving):.1f}  (positive on {pos}/{len(boards)} boards)")
    print(f"chord-clicks / 3BV:  mean={statistics.mean([a/b for a, b in zip(cc, bv)]):.3f}")
    if boards:
        mine = board_mine(boards[0])
        c, d = chord_clicks_greedy(mine)
        print(f"example board0: 3BV={three_bv(mine)}  chord={c}  breakdown={d}")

if __name__ == "__main__":
    main()
