# -*- coding: utf-8 -*-
"""Definitive paired McNemar: DavidNHill (native Java, per-board) vs SweepMind
(per-board) on the SAME BoardHunter corpus."""
import json, glob, math, sys
from collections import Counter

WORK = r"C:\Users\benin\Documents\deepseek-harness\default-workspace"

def load_dh(path):
    """Parse DavidNHill per-board output (RESULT <i> <WON|LOST>)."""
    d = {}
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if line.startswith("RESULT"):
            _, i, r = line.split()
            d[int(i)] = (r == "WON")
    return d

def load_sw_jsonl(globpat):
    """Load SweepMind per-board results from jsonl (board_id -> result)."""
    d = {}
    for f in sorted(glob.glob(globpat)):
        for line in open(f, encoding="utf-8"):
            line = line.strip()
            if not line: continue
            try: r = json.loads(line)
            except Exception: continue
            d[r["board_id"]] = (r["result"] == "win")
    return d

def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value (binomial tail)."""
    if b + c == 0:
        return 1.0
    n = b + c
    p = 0.0
    for k in range(n + 1):
        prob = math.comb(n, k) * (0.5 ** n)
        if prob <= math.comb(n, min(b, c)) * (0.5 ** n) + 1e-300:
            p += prob
    return p

def compare(dh, sw, label):
    common = sorted(set(dh) & set(sw))
    dhw = sum(1 for k in dh if dh[k])
    sww = sum(1 for k in sw if sw[k])
    both_win = dh_win_sw_lose = dh_lose_sw_win = both_lose = 0
    for k in common:
        a = dh[k]; b = sw[k]
        if a and b: both_win += 1
        elif a and not b: dh_win_sw_lose += 1
        elif not a and b: dh_lose_sw_win += 1
        else: both_lose += 1
    n = len(common)
    p = mcnemar_exact(dh_win_sw_lose, dh_lose_sw_win)
    print("=" * 72)
    print(f"{label}: n={n} common boards")
    print(f"  DavidNHill wins={dhw}/{len(dh)} ({dhw/len(dh)*100:.2f}%)   SweepMind wins={sww}/{len(sw)} ({sww/len(sw)*100:.2f}%)")
    print(f"  both_win={both_win}  DH_win_SW_lose={dh_win_sw_lose}  DH_lose_SW_win={dh_lose_sw_win}  both_lose={both_lose}")
    net = dh_win_sw_lose - dh_lose_sw_win
    print(f"  net (DH - SW) = {net} boards = {net/n*100:+.2f}pp")
    print(f"  McNemar exact two-sided p = {p:.4f}")
    # discordant direction
    print(f"  discordant={dh_win_sw_lose+dh_lose_sw_win}  (DH better {dh_win_sw_lose} : {dh_lose_sw_win} SW better)")
    return dict(dh_win_sw_lose=dh_win_sw_lose, dh_lose_sw_win=dh_lose_sw_win, both_win=both_win, both_lose=both_lose, n=n, p=p)

if __name__ == "__main__":
    dh_safe = load_dh(WORK + r"\davidnhill_head2head\dh_expert_rand_safe.txt")
    dh_zero = load_dh(WORK + r"\davidnhill_head2head\dh_expert_rand_zero.txt")
    print(f"DH safe: {len(dh_safe)} boards, {sum(dh_safe.values())} wins")
    print(f"DH zero: {len(dh_zero)} boards, {sum(dh_zero.values())} wins")

    # SweepMind per-board sources
    sw_safe_baseline = load_sw_jsonl(WORK + r"\deliverables\Minesweep_AI_v17_release\bench\runs_paired_cap\baseline\nf_expert_rand_safe*.jsonl")
    sw_safe_v17c = load_sw_jsonl(WORK + r"\v16_web_work\v18_official\v17c_expert_rand_safe*.jsonl")
    sw_zero_v17c = load_sw_jsonl(WORK + r"\v16_web_work\v18_official\v17c_expert_rand_zero*.jsonl")

    print(f"\nSW safe baseline: {len(sw_safe_baseline)} boards, {sum(sw_safe_baseline.values())} wins")
    print(f"SW safe v17c:     {len(sw_safe_v17c)} boards, {sum(sw_safe_v17c.values())} wins")
    print(f"SW zero v17c:     {len(sw_zero_v17c)} boards, {sum(sw_zero_v17c.values())} wins")

    if sw_safe_baseline:
        compare(dh_safe, sw_safe_baseline, "expert_rand_safe: DH vs SW (current baseline)")
    if sw_safe_v17c:
        compare(dh_safe, sw_safe_v17c, "expert_rand_safe: DH vs SW (V17+C)")
    if sw_zero_v17c:
        compare(dh_zero, sw_zero_v17c, "expert_rand_zero: DH vs SW (V17+C)")
