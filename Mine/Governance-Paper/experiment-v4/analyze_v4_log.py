#!/usr/bin/env python3
r"""
analyze_v4_log.py — same analysis as analyze_v4.py but reads run-log.jsonl directly,
so it works on PARTIAL or interrupted runs (the CSV is only written at completion).

Usage: python analyze_v4_log.py runs/<model-tag>
"""
from __future__ import annotations
import json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

ARMS = ["A0", "A2", "A1"]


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


def gee(long, arm_a, arm_b):
    try:
        import statsmodels.api as sm
        from statsmodels.genmod.cov_struct import Exchangeable
        from statsmodels.genmod.families import Binomial
        sub = long[long["arm"].isin([arm_a, arm_b])].copy()
        sub["is_b"] = (sub["arm"] == arm_b).astype(int)
        md = sm.GEE.from_formula("passed ~ is_b", groups="task", data=sub,
                                 cov_struct=Exchangeable(), family=Binomial())
        r = md.fit()
        return {"method": "GEE(cluster=task)", "or": float(np.exp(r.params["is_b"])),
                "p": float(r.pvalues["is_b"])}
    except Exception as e:
        return {"method": "unavailable", "error": str(e)}


def main():
    d = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "runs/default")
    logp = os.path.join(d, "run-log.jsonl")
    recs = [json.loads(l) for l in open(logp) if l.strip()]
    df = pd.DataFrame([{"task": r["task"], "sample": r["sample"], "arm": r["arm"],
                        "constraints": r["constraints"], "met": r["met"],
                        "load_ok": r["load_ok"]} for r in recs])
    print(f"[{len(df)} results so far across {df['task'].nunique()} tasks, "
          f"{df['sample'].nunique()} samples; arms present: {sorted(df['arm'].unique())}]\n",
          file=sys.stderr)

    # only keep tasks that have all three arms for fair paired comparison
    counts = df.groupby(["task", "arm"]).size().unstack("arm")
    complete_tasks = [t for t in counts.index if all(a in counts.columns and counts.loc[t, a] > 0 for a in ARMS)]
    df = df[df["task"].isin(complete_tasks)]

    per_arm = {}
    for arm in ARMS:
        a = df[df["arm"] == arm]
        met, con = int(a["met"].sum()), int(a["constraints"].sum())
        task_rate = a.groupby("task").apply(lambda g: g["met"].sum() / g["constraints"].sum(),
                                            include_groups=False)
        per_arm[arm] = {"pass_pct": round(100 * met / con, 1) if con else None,
                        "task_mean_pct": round(100 * task_rate.mean(), 1),
                        "load_fail_pct": round(100 * (1 - a["load_ok"].mean()), 1)}

    tk = (df.groupby(["task", "arm"]).apply(lambda g: g["met"].sum() / g["constraints"].sum(),
                                            include_groups=False).unstack("arm"))
    paired = {
        "A1_vs_A0": wilcoxon_safe(tk["A1"].values, tk["A0"].values),
        "A2_vs_A0": wilcoxon_safe(tk["A2"].values, tk["A0"].values),
        "A1_vs_A2": wilcoxon_safe(tk["A1"].values, tk["A2"].values),
    }

    long_rows = []
    for r in recs:
        if r["task"] in complete_tasks:
            for cname, ok in r["detail"].items():
                long_rows.append({"task": r["task"], "arm": r["arm"], "passed": int(bool(ok))})
    long = pd.DataFrame(long_rows)
    me = {"A1_vs_A0": gee(long, "A0", "A1"), "A1_vs_A2": gee(long, "A2", "A1")} if not long.empty else {}

    out = _native({
        "dir": d, "n_complete_tasks": len(complete_tasks), "complete_tasks": complete_tasks,
        "per_arm": per_arm,
        "task_level_table": {t: {a: (round(100 * tk.loc[t, a], 1) if a in tk.columns and not pd.isna(tk.loc[t, a]) else None) for a in ARMS} for t in tk.index},
        "paired_task_tests": paired, "mixed_effects": me,
        "interpretation": {
            "spec_beats_cot": bool(per_arm["A1"]["task_mean_pct"] > per_arm["A2"]["task_mean_pct"]),
            "spec_minus_cot_pts": round(per_arm["A1"]["task_mean_pct"] - per_arm["A2"]["task_mean_pct"], 1),
            "cot_minus_direct_pts": round(per_arm["A2"]["task_mean_pct"] - per_arm["A0"]["task_mean_pct"], 1),
        },
    })
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
