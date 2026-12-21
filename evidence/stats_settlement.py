# -*- coding: utf-8 -*-
"""Statistical settlement: is SweepMind's gap to DavidNHill on the official
BoardHunter corpus within sampling noise?

Key numbers (same 1000-board corpus):
  expert_rand_zero: SweepMind 511/1000, DavidNHill 522/1000
  expert_rand_safe: SweepMind 360/1000, DavidNHill 383/1000
"""
import math
from math import sqrt

def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z*z/n
    c = (p + z*z/(2*n))/den
    m = z*sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return (c-m, c+m)

def two_sample_z(k1, n1, k2, n2):
    p1, p2 = k1/n1, k2/n2
    p = (k1+k2)/(n1+n2)
    se = sqrt(p*(1-p)*(1/n1 + 1/n2))
    return (p1-p2)/se if se > 0 else 0.0

def sample_size_for_delta(p0, delta, power=0.8, alpha=0.05, paired=False):
    # two independent proportions, two-sided
    z_a = 1.95996; z_b = 0.84162
    p1 = p0 + delta
    pbar = (p0+p1)/2
    n = (z_a*sqrt(2*pbar*(1-pbar)) + z_b*sqrt(p0*(1-p0)+p1*(1-p1)))**2 / (delta**2)
    return n

def norm_cdf(z):
    return 0.5*(1+math.erf(z/sqrt(2)))

pairs = [
    ("expert_rand_zero", 511, 522, 1000),
    ("expert_rand_safe", 360, 383, 1000),
]
print("="*78)
print("STATISTICAL SETTLEMENT: SweepMind vs DavidNHill (same 1000-board corpus)")
print("="*78)
for name, sw, dh, n in pairs:
    swp, dhp = sw/n, dh/n
    w_sw = wilson(sw, n); w_dh = wilson(dh, n)
    z = two_sample_z(sw, n, dh, n)
    # two-sided p (approx normal)
    p2 = 2*(1-norm_cdf(abs(z)))
    print(f"\n{name}:")
    print(f"  SweepMind  {sw}/{n} = {swp*100:.2f}%   Wilson95 [{w_sw[0]*100:.2f}, {w_sw[1]*100:.2f}]")
    print(f"  DavidNHill {dh}/{n} = {dhp*100:.2f}%   Wilson95 [{w_dh[0]*100:.2f}, {w_dh[1]*100:.2f}]")
    print(f"  gap = {(dhp-swp)*100:+.2f}pp ({dh-sw} boards);  z={z:+.2f}  two-sided p={p2:.3f}")
    print(f"  CI overlap: [{max(w_sw[0],w_dh[0])*100:.2f}, {min(w_sw[1],w_dh[1])*100:.2f}] -> {'OVERLAPS (indistinguishable)' if w_sw[1]>w_dh[0] else 'DISJOINT'}")

print("\n" + "="*78)
print("POWER: boards needed (per arm) to detect a gap of delta at 80% power, alpha=0.05")
print("="*78)
p0 = 0.36
for delta in (0.005, 0.01, 0.015, 0.02, 0.03, 0.05):
    n = sample_size_for_delta(p0, delta)
    print(f"  delta={delta*100:>4.1f}pp  ->  n={int(math.ceil(n)):>7} per arm  (total {2*int(math.ceil(n))})")
print("\nConclusion: with n=1000 the smallest detectable (significant) gap at 80% power")
n1 = sample_size_for_delta(0.36, 0.0)
# invert: what delta is detectable at n=1000?
import numpy as np
for delta in np.linspace(0.02, 0.06, 100):
    n_need = sample_size_for_delta(0.36, delta)
    if n_need <= 1000:
        print(f"  at n=1000, detectable delta ~ {delta*100:.1f}pp")
        break
