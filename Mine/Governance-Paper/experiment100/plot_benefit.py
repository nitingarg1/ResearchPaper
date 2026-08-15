#!/usr/bin/env python3
"""plot_benefit.py — figures for the SDD benefit (modeled lifecycle effort).

Reads results-100.csv, applies the stage-cost model from the paper, and writes:
  ../submission/figures/fig5-cumulative-cost.png
  ../submission/figures/fig6-stage-distribution.png
Run: python plot_benefit.py
"""
import csv, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "submission", "figures"))
os.makedirs(OUT, exist_ok=True)
W = {"spec": 1, "drift": 3, "review": 10, "prod": 100}
STAGES = ["spec", "drift", "review", "prod"]
LABELS = {"spec": "Specification", "drift": "Drift\ndetection", "review": "Late\nreview", "prod": "Production"}

rows = list(csv.DictReader(open(os.path.join(HERE, "results-100.csv"))))
a0 = Counter(r["A0_caught_stage"] for r in rows)
a1 = Counter(r["A1_caught_stage"] for r in rows)

# --- Fig 5: cumulative lifecycle cost across stages ---
def cumulative(counter):
    cum, total = [], 0
    for s in STAGES:
        total += counter.get(s, 0) * W[s]
        cum.append(total)
    return cum

c0, c1 = cumulative(a0), cumulative(a1)
x = range(len(STAGES))
plt.figure(figsize=(6.4, 4.0))
plt.plot(x, c0, "o-", color="#dd4b39", lw=2.2, label=f"Unconstrained (total {c0[-1]})")
plt.plot(x, c1, "s-", color="#34a853", lw=2.2, label=f"Spec-driven (total {c1[-1]})")
plt.xticks(list(x), [LABELS[s].replace("\n", " ") for s in STAGES])
plt.ylabel("Cumulative cost-to-fix (weighted units)")
plt.xlabel("Lifecycle stage where defects are caught")
plt.title("Modeled lifecycle effort: SDD vs unconstrained (100 cases)")
plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
f5 = os.path.join(OUT, "fig5-cumulative-cost.png")
plt.savefig(f5, dpi=150); plt.close()

# --- Fig 6: stage distribution (where the 100 cases are caught) ---
plt.figure(figsize=(6.4, 4.0))
i = range(len(STAGES))
bw = 0.38
plt.bar([k - bw/2 for k in i], [a0.get(s, 0) for s in STAGES], bw, color="#dd4b39", label="Unconstrained")
plt.bar([k + bw/2 for k in i], [a1.get(s, 0) for s in STAGES], bw, color="#34a853", label="Spec-driven")
plt.xticks(list(i), [LABELS[s].replace("\n", " ") for s in STAGES])
plt.ylabel("Number of cases (of 100)")
plt.xlabel("Stage where the required constraint is satisfied")
plt.title("Defect-catch distribution across 100 cases")
plt.legend(); plt.grid(axis="y", alpha=0.3); plt.tight_layout()
f6 = os.path.join(OUT, "fig6-stage-distribution.png")
plt.savefig(f6, dpi=150); plt.close()

benefit = round(c0[-1] / c1[-1], 1)
print(f"escape cost A0={c0[-1]} A1={c1[-1]} benefit={benefit}x")
print("wrote", f5)
print("wrote", f6)
