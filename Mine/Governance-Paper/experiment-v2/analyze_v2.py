#!/usr/bin/env python3
"""analyze_v2.py — honest stats on the held-out study. Paired comparison + effect size.

Reports, per arm, the fraction of held-out robustness criteria satisfied, the paired
difference, a sign-test p-value (stdlib only), and a sensitivity table for the
cost-weight model (so the benefit number is not a single cherry-picked figure).
Run: python analyze_v2.py
"""
import csv, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "results-v2.csv"))))
n = len(rows)
tot_c = sum(int(r["criteria"]) for r in rows)
a0 = sum(int(r["A0_met"]) for r in rows)
a1 = sum(int(r["A1_met"]) for r in rows)

# paired per-case adherence rate
diffs = [(int(r["A1_met"]) - int(r["A0_met"])) / int(r["criteria"]) for r in rows]
wins = sum(1 for d in diffs if d > 0); losses = sum(1 for d in diffs if d < 0); ties = sum(1 for d in diffs if d == 0)


def sign_test_p(w, l):
    # two-sided sign test, exact binomial at p=0.5 over (w+l) decisive pairs
    m = w + l
    if m == 0:
        return 1.0
    k = min(w, l)
    cum = sum(math.comb(m, i) for i in range(0, k + 1)) / (2 ** m)
    return min(1.0, 2 * cum)


p = sign_test_p(wins, losses)
a0_rate = round(100 * a0 / tot_c, 1)
a1_rate = round(100 * a1 / tot_c, 1)

# sensitivity: map held-out MISSES to a "prod escape" cost under different weight models.
# A criterion satisfied = caught early (spec, w=1); missed = escapes (prod, w=W_prod).
def benefit(w_prod):
    miss0 = tot_c - a0; miss1 = tot_c - a1
    c0 = a0 * 1 + miss0 * w_prod
    c1 = a1 * 1 + miss1 * w_prod
    return round(c0 / c1, 2) if c1 else None

out = {
    "cases": n, "held_out_criteria_total": tot_c,
    "A0_adherence_pct": a0_rate, "A1_adherence_pct": a1_rate,
    "abs_improvement_pts": round(a1_rate - a0_rate, 1),
    "paired_wins_A1": wins, "losses_A1": losses, "ties": ties,
    "sign_test_p": round(p, 4),
    "sensitivity_benefit_ratio": {"w_prod=10": benefit(10), "w_prod=25": benefit(25),
                                   "w_prod=50": benefit(50), "w_prod=100": benefit(100)},
}
open(os.path.join(HERE, "results-v2.json"), "w").write(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
