#!/usr/bin/env python3
"""benefit.py — aggregate results-100.csv into SDD-benefit stats. Run after run_study.py."""
import csv, json, os
W = {"spec": 1, "drift": 3, "review": 10, "prod": 100}
PRE = {"spec", "drift"}
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "results-100.csv"))))
a0 = sum(W[r["A0_caught_stage"]] for r in rows)
a1 = sum(W[r["A1_caught_stage"]] for r in rows)
out = {"cases": len(rows), "escape_cost_A0": a0, "escape_cost_A1": a1,
       "benefit_ratio": round(a0 / a1, 1) if a1 else None,
       "shift_left_pct_A1": round(100 * sum(1 for r in rows if r["A1_caught_stage"] in PRE) / len(rows), 1),
       "prod_escapes_A0": sum(1 for r in rows if r["A0_caught_stage"] == "prod"),
       "prod_escapes_A1": sum(1 for r in rows if r["A1_caught_stage"] == "prod")}
open(os.path.join(here, "results.json"), "w").write(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
