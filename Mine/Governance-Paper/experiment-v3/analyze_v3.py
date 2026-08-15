#!/usr/bin/env python3
r"""
analyze_v3.py — honest statistics for the three-arm, multi-sample study.

Answers two reviewer criticisms head-on:

  (#2 CoT control) We report A0 (direct), A2 (chain-of-thought, no spec), and A1
      (spec-first). The decisive contrast is A1 vs A2: if A1 > A2, *specification*
      adds value beyond generic deliberation. If A1 ~= A2, the effect is just CoT.

  (#3 pseudo-replication) v2 ran a sign test over 50 "cases" that were really
      10 families x 5 variants, treating clustered samples as independent and
      inflating p. Here we (a) aggregate samples to family-level adherence and run
      PAIRED tests over the 10 families (the honest unit), and (b) fit a
      mixed-effects logistic model on per-criterion outcomes with family as a
      random intercept, which models the clustering instead of ignoring it.

Usage: python analyze_v3.py runs/<model-tag>
Input: <dir>/results-v3.csv  (model,family,sample,arm,criteria,met)
Output: <dir>/analysis-v3.json  + console summary
"""
from __future__ import annotations
import json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

ARMS = ["A0", "A2", "A1"]


def wilcoxon_safe(x, y):
    """Paired Wilcoxon signed-rank over family means; fall back to sign test if all ties."""
    d = np.asarray(x) - np.asarray(y)
    if np.allclose(d, 0):
        return {"test": "wilcoxon", "stat": None, "p": 1.0, "note": "all ties"}
    try:
        s, p = stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided")
        return {"test": "wilcoxon", "stat": float(s), "p": float(p)}
    except Exception as e:
        # exact sign test fallback
        pos = int(np.sum(d > 0)); neg = int(np.sum(d < 0)); m = pos + neg
        p = 1.0 if m == 0 else min(1.0, 2 * stats.binom.cdf(min(pos, neg), m, 0.5))
        return {"test": "sign", "pos": pos, "neg": neg, "p": float(p), "note": str(e)}


def mixed_effects(long: pd.DataFrame, arm_a: str, arm_b: str):
    """Mixed logistic: criterion-level pass ~ arm + (1|family). Returns arm coef + p.
    Models the family clustering the v2 sign test ignored."""
    try:
        import statsmodels.formula.api as smf
        sub = long[long["arm"].isin([arm_a, arm_b])].copy()
        sub["is_b"] = (sub["arm"] == arm_b).astype(int)
        # Binomial GLM with family as a fixed cluster is unstable with separation;
        # use GEE with exchangeable correlation clustered on family (robust, no MLE separation).
        import statsmodels.api as sm
        from statsmodels.genmod.cov_struct import Exchangeable
        from statsmodels.genmod.families import Binomial
        md = sm.GEE.from_formula("passed ~ is_b", groups="family", data=sub,
                                 cov_struct=Exchangeable(), family=Binomial())
        r = md.fit()
        return {"method": "GEE(exchangeable, cluster=family)",
                "coef_is_b": float(r.params["is_b"]), "p": float(r.pvalues["is_b"]),
                "or": float(np.exp(r.params["is_b"]))}
    except Exception as e:
        return {"method": "unavailable", "error": str(e)}


def _native(o):
    """Recursively coerce numpy scalar types to JSON-serializable Python natives."""
    if isinstance(o, dict):
        return {k: _native(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_native(v) for v in o]
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "runs/default"
    d = os.path.abspath(d)
    df = pd.read_csv(os.path.join(d, "results-v3.csv"))

    # ---- per-arm overall adherence (criteria satisfied / criteria total) ----
    per_arm = {}
    for arm in ARMS:
        a = df[df["arm"] == arm]
        met, crit = int(a["met"].sum()), int(a["criteria"].sum())
        # bootstrap CI over family means for honesty about clustering
        fam_rate = a.groupby("family").apply(lambda g: g["met"].sum() / g["criteria"].sum(), include_groups=False)
        boot = [np.mean(np.random.choice(fam_rate.values, len(fam_rate), replace=True))
                for _ in range(5000)]
        per_arm[arm] = {"adherence_pct": round(100 * met / crit, 1),
                        "family_mean_pct": round(100 * fam_rate.mean(), 1),
                        "ci95": [round(100 * np.percentile(boot, 2.5), 1),
                                 round(100 * np.percentile(boot, 97.5), 1)]}

    # ---- family-level adherence matrix (rows=family, cols=arm) for paired tests ----
    fam = (df.groupby(["family", "arm"]).apply(lambda g: g["met"].sum() / g["criteria"].sum(), include_groups=False)
             .unstack("arm"))
    paired = {
        "A1_vs_A0": wilcoxon_safe(fam["A1"].values, fam["A0"].values),
        "A2_vs_A0": wilcoxon_safe(fam["A2"].values, fam["A0"].values),
        "A1_vs_A2": wilcoxon_safe(fam["A1"].values, fam["A2"].values),  # the decisive contrast
    }

    # ---- long per-criterion frame for the mixed model ----
    # reconstruct criterion-level rows from run-log.jsonl (has per-check booleans)
    long_rows = []
    logp = os.path.join(d, "run-log.jsonl")
    if os.path.exists(logp):
        for line in open(logp):
            r = json.loads(line)
            for cname, ok in r["detail"].items():
                long_rows.append({"family": r["family"], "arm": r["arm"],
                                  "sample": r["sample"], "criterion": cname,
                                  "passed": int(bool(ok))})
    long = pd.DataFrame(long_rows)
    me = {}
    if not long.empty:
        me = {"A1_vs_A0": mixed_effects(long, "A0", "A1"),
              "A1_vs_A2": mixed_effects(long, "A2", "A1")}

    out = {
        "dir": d,
        "n_families": int(df["family"].nunique()),
        "samples_per_cell": int(df["sample"].nunique()),
        "arms": ARMS,
        "per_arm_adherence": per_arm,
        "family_level_table": {f: {a: round(100 * fam.loc[f, a], 1) for a in ARMS}
                               for f in fam.index},
        "paired_family_tests": paired,
        "mixed_effects": me,
        "interpretation": {
            "spec_beats_cot": bool(per_arm["A1"]["family_mean_pct"] > per_arm["A2"]["family_mean_pct"]),
            "spec_minus_cot_pts": round(per_arm["A1"]["family_mean_pct"] - per_arm["A2"]["family_mean_pct"], 1),
            "cot_minus_direct_pts": round(per_arm["A2"]["family_mean_pct"] - per_arm["A0"]["family_mean_pct"], 1),
            "decisive_contrast": "A1_vs_A2",
        },
    }
    out = _native(out)
    with open(os.path.join(d, "analysis-v3.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
