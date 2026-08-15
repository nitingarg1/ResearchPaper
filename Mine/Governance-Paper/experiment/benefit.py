#!/usr/bin/env python3
"""benefit.py — compute SDD benefit from injected-defects.csv.

Stage cost weights (relative cost to fix when caught at that stage):
  spec=1, drift=3, review=10, prod=100  (left-shift = cheaper)
EscapeCost(arm) = sum of weight(stage each defect is caught).
Benefit ratio = EscapeCost(A0)/EscapeCost(A1). ShiftLeft% = % caught pre-checkin.
Run: python benefit.py > results.json
"""
import csv, json, os
W = {"spec": 1, "drift": 3, "review": 10, "prod": 100}
PRECHECKIN = {"spec", "drift"}
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "injected-defects.csv"))))
a0 = sum(W[r["A0_caught_stage"]] for r in rows)
a1 = sum(W[r["A1_caught_stage"]] for r in rows)
shift = round(100 * sum(1 for r in rows if r["A1_caught_stage"] in PRECHECKIN) / len(rows), 1)
esc0 = sum(1 for r in rows if r["A0_caught_stage"] == "prod")
esc1 = sum(1 for r in rows if r["A1_caught_stage"] == "prod")
out = {"defects": len(rows), "escape_cost_A0": a0, "escape_cost_A1": a1,
       "benefit_ratio": round(a0 / a1, 1), "shift_left_pct_A1": shift,
       "escaped_to_prod_A0": esc0, "escaped_to_prod_A1": esc1}
print(json.dumps(out, indent=2))
