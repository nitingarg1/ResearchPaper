#!/usr/bin/env python3
"""plot_v2.py — figures for the held-out study. Reads results-v2.csv + results-v2.json.
Writes ../submission/figures/fig5-adherence.png and fig6-sensitivity.png."""
import csv, json, os
from collections import defaultdict
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "submission", "figures"))
os.makedirs(OUT, exist_ok=True)

rows = list(csv.DictReader(open(os.path.join(HERE, "results-v2.csv"))))
res = json.load(open(os.path.join(HERE, "results-v2.json")))

# Fig 5: per-family adherence %, A0 vs A1
fam = defaultdict(lambda: [0, 0, 0])
for r in rows:
    fam[r["family"]][0] += int(r["A0_met"]); fam[r["family"]][1] += int(r["A1_met"]); fam[r["family"]][2] += int(r["criteria"])
names = list(fam.keys())
a0 = [100 * fam[k][0] / fam[k][2] for k in names]
a1 = [100 * fam[k][1] / fam[k][2] for k in names]
x = range(len(names)); bw = 0.38
plt.figure(figsize=(8.2, 4.2))
plt.bar([i - bw/2 for i in x], a0, bw, color="#dd4b39", label=f"Unconstrained ({res['A0_adherence_pct']}% overall)")
plt.bar([i + bw/2 for i in x], a1, bw, color="#34a853", label=f"Spec-first ({res['A1_adherence_pct']}% overall)")
plt.xticks(list(x), names, rotation=35, ha="right")
plt.ylabel("Held-out criteria satisfied (%)"); plt.ylim(0, 105)
import math
_p = res['sign_test_p']
_plabel = "p<1e-6" if _p < 1e-6 else f"p={_p:.3f}"
plt.title(f"Adherence to UNSTATED quality criteria by task (n={res['cases']}, {_plabel})")
plt.legend(); plt.grid(axis="y", alpha=0.3); plt.tight_layout()
f5 = os.path.join(OUT, "fig5-adherence.png"); plt.savefig(f5, dpi=150); plt.close()

# Fig 6: sensitivity of benefit ratio to production-cost weight
s = res["sensitivity_benefit_ratio"]
ws = [10, 25, 50, 100]; vals = [s[f"w_prod={w}"] for w in ws]
plt.figure(figsize=(6.0, 4.0))
plt.plot(ws, vals, "o-", color="#4d90fe", lw=2.2)
for w, v in zip(ws, vals):
    plt.annotate(f"{v}×", (w, v), textcoords="offset points", xytext=(0, 8), ha="center")
plt.xlabel("Assumed production escape cost weight (w_prod)")
plt.ylabel("Modeled benefit ratio (×)")
plt.title("Benefit ratio is sensitive to the cost-weight assumption")
plt.grid(alpha=0.3); plt.tight_layout()
f6 = os.path.join(OUT, "fig6-sensitivity.png"); plt.savefig(f6, dpi=150); plt.close()
print("wrote", f5); print("wrote", f6)
