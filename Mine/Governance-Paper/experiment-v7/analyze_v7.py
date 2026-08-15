#!/usr/bin/env python3
r"""
analyze_v7.py — vibe vs spec-execute vs spec+vibe. Reads run-log.jsonl (works on partial runs).
Key contrasts:
  spec_vs_vibe       : does authoring a spec then executing it by path beat multi-step vibe coding?
  specvibe_vs_vibe   : does spec-guided iterative building beat unguided iterative building?
  specvibe_vs_spec   : does iterating help on top of spec-execute?
Reports per-arm pass%, load-fail%, mean files, SPEC.md presence.

Usage: python analyze_v7.py runs/<model-tag>
"""
from __future__ import annotations
import json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

ARMS = ["A_vibe", "A_spec", "A_specvibe"]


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
    df = pd.DataFrame([{k: r[k] for k in ("task", "sample", "arm", "constraints", "met", "load_ok", "n_files", "spec_present")} for r in recs])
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
            "mean_files": round(a["n_files"].mean(), 1),
            "n": int(len(a)),
        }

    piv = df.pivot_table(index=["task", "sample"], columns="arm", values="met", aggfunc="first")

    def pair(x, y):
        if x in piv.columns and y in piv.columns:
            sub = piv[[x, y]].dropna()
            if len(sub) >= 1:
                return {**wilcoxon_safe(sub[x].values, sub[y].values), "n_pairs": int(len(sub))}
        return {"note": "insufficient pairs"}

    paired = {
        "spec_vs_vibe": pair("A_spec", "A_vibe"),
        "specvibe_vs_vibe": pair("A_specvibe", "A_vibe"),
        "specvibe_vs_spec": pair("A_specvibe", "A_spec"),
    }

    def delta(x, y):
        return (round(per_arm[x]["pass_pct"] - per_arm[y]["pass_pct"], 1)
                if x in per_arm and y in per_arm else None)

    out = _native({
        "dir": d, "per_arm": per_arm, "paired": paired,
        "interpretation": {
            "spec_minus_vibe_pts": delta("A_spec", "A_vibe"),
            "specvibe_minus_vibe_pts": delta("A_specvibe", "A_vibe"),
            "specvibe_minus_spec_pts": delta("A_specvibe", "A_spec"),
        },
    })
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
