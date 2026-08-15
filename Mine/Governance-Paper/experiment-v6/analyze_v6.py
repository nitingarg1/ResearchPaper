#!/usr/bin/env python3
r"""
analyze_v6.py — staged spec-driven study. Reads run-log.jsonl (works on partial runs).
Key contrasts:
  A1_staged vs A1_oneshot : does treating the spec as a SEPARATE governing artifact (author spec,
                            then implement from it in a fresh step) beat cramming spec+code into
                            one prompt? This is the user's hypothesis and the framework's claim.
  A1_* vs A0              : does spec discipline (either form) beat direct build?
Also reports load-failure rate and SPEC.md presence per arm.

Usage: python analyze_v6.py runs/<model-tag>
"""
from __future__ import annotations
import json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

ARMS = ["A0", "A1_oneshot", "A1_staged"]


def _native(o):
    if isinstance(o, dict): return {k: _native(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_native(v) for v in o]
    if isinstance(o, np.bool_): return bool(o)
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, np.floating): return float(o)
    return o


def wilcoxon_safe(x, y):
    d = np.asarray(x) - np.asarray(y)
    if np.allclose(d, 0):
        return {"test": "wilcoxon", "p": 1.0, "note": "all ties"}
    try:
        s, p = stats.wilcoxon(x, y, alternative="two-sided")
        return {"test": "wilcoxon", "stat": float(s), "p": float(p)}
    except Exception as e:
        pos = int(np.sum(d > 0)); neg = int(np.sum(d < 0)); m = pos + neg
        p = 1.0 if m == 0 else min(1.0, 2 * stats.binom.cdf(min(pos, neg), m, 0.5))
        return {"test": "sign", "pos": pos, "neg": neg, "p": float(p), "note": str(e)}


def main():
    d = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "runs/default")
    recs = [json.loads(l) for l in open(os.path.join(d, "run-log.jsonl")) if l.strip()]
    df = pd.DataFrame([{k: r[k] for k in ("task", "sample", "arm", "constraints", "met", "load_ok", "spec_present")} for r in recs])
    print(f"[{len(df)} cells; arms: {sorted(df['arm'].unique())}]", file=sys.stderr)

    per_arm = {}
    for arm in ARMS:
        a = df[df["arm"] == arm]
        if a.empty:
            continue
        met, con = int(a["met"].sum()), int(a["constraints"].sum())
        per_arm[arm] = {
            "pass_pct": round(100 * met / con, 1),
            "mean_per_cell_pct": round(100 * (a["met"] / a["constraints"]).mean(), 1),
            "load_fail_pct": round(100 * (1 - a["load_ok"].mean()), 1),
            "n": int(len(a)),
        }

    # paired by (task, sample) where both arms present
    piv = df.pivot_table(index=["task", "sample"], columns="arm",
                         values="met", aggfunc="first")
    paired = {}
    def pair(x, y):
        sub = piv[[x, y]].dropna()
        if len(sub) >= 1:
            return {**wilcoxon_safe(sub[x].values, sub[y].values), "n_pairs": int(len(sub))}
        return {"note": "no pairs"}
    if set(["A1_staged", "A1_oneshot"]).issubset(piv.columns):
        paired["staged_vs_oneshot"] = pair("A1_staged", "A1_oneshot")
    if set(["A1_staged", "A0"]).issubset(piv.columns):
        paired["staged_vs_direct"] = pair("A1_staged", "A0")
    if set(["A1_oneshot", "A0"]).issubset(piv.columns):
        paired["oneshot_vs_direct"] = pair("A1_oneshot", "A0")

    out = _native({
        "dir": d, "per_arm": per_arm, "paired": paired,
        "interpretation": {
            "staged_minus_oneshot_pts": (round(per_arm["A1_staged"]["pass_pct"] - per_arm["A1_oneshot"]["pass_pct"], 1)
                                         if "A1_staged" in per_arm and "A1_oneshot" in per_arm else None),
            "staged_minus_direct_pts": (round(per_arm["A1_staged"]["pass_pct"] - per_arm["A0"]["pass_pct"], 1)
                                        if "A1_staged" in per_arm and "A0" in per_arm else None),
        },
    })
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
