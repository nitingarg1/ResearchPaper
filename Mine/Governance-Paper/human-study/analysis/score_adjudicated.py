#!/usr/bin/env python3
"""
Re-score the human study on the ADJUDICATED ground truth (see ADJUDICATED-GROUND-TRUTH.md).
Fixes the two artifacts of the raw scorer: narrow executable ground truth, and `other`-tag misses.

Recall = distinct real drifts reported / adjudicated real-drift count for that service.
Reports Baseline vs Code-only for recall, effort, confidence; paired Wilcoxon (per reviewer, since
every reviewer did one Baseline + one Code-only); and Fleiss kappa per service+condition on the
canonical-drift found/not-found vectors.
"""
import csv, os, itertools, statistics as st

HERE = os.path.dirname(__file__)
REAL_TOTAL = {"A": 11, "B": 10}

# canonical drift universe per service (for kappa vectors)
UNIVERSE = {
    "A": ["A_transfer_idempotent_raises","A_transfer_not_atomic","A_transfer_moves_funds",
          "A_assets_conserved","A_transfer_credits_dest_withdrawal","A_transfer_bypasses_source_limit",
          "A_close_extra_today_txn_rule","A_zero_close_tolerance","A_statement_opening_signbug",
          "A_interest_rate_zero_accepted","A_limit_reset_on_setlimit"],
    "B": ["B_daily_limit_not_enforced","B_statement_closing_mismatch","B_statement_opening_hardcoded",
          "B_transfer_idempotent_raises","B_transfer_applies_withdraw_limit","B_closed_account_unqueryable",
          "B_transfer_not_atomic","B_total_assets_excludes_closed","B_interest_zero_not_recorded",
          "B_daily_limit_zero_accepted"],
}


def load():
    rows = []
    with open(os.path.join(HERE, "adjudicated.csv")) as f:
        lines = [ln for ln in f if not ln.lstrip().startswith("#")]
        for r in csv.DictReader(lines, skipinitialspace=True):
            if not r.get("reviewer") or r["reviewer"].startswith("#"):
                continue
            found = [x for x in r["real_drifts_found"].split(";") if x]
            rows.append({
                "reviewer": r["reviewer"], "service": r["service"],
                "condition": r["condition"], "minutes": float(r["minutes"]),
                "confidence": int(r["confidence"]),
                "found": set(found), "n_found": len(found),
                "recall": len(found) / REAL_TOTAL[r["service"]],
            })
    return rows


def wilcoxon_signed(pairs):
    """pairs: list of (baseline_val, codeonly_val). Returns (W, approx p) via normal approx.
    Small n; report descriptively. Returns None if <1 nonzero diff."""
    diffs = [b - c for b, c in pairs if (b - c) != 0]
    n = len(diffs)
    if n == 0:
        return None, None
    ranks = sorted(range(n), key=lambda i: abs(diffs[i]))
    rank_val = [0] * n
    for pos, i in enumerate(ranks, 1):
        rank_val[i] = pos
    W_plus = sum(rank_val[i] for i in range(n) if diffs[i] > 0)
    W_minus = sum(rank_val[i] for i in range(n) if diffs[i] < 0)
    W = min(W_plus, W_minus)
    mean = n * (n + 1) / 4
    sd = (n * (n + 1) * (2 * n + 1) / 24) ** 0.5
    if sd == 0:
        return W, None
    import math
    z = (W - mean) / sd
    p = 2 * 0.5 * math.erfc(abs(z) / math.sqrt(2))
    return W, round(p, 3)


def fleiss(vectors, universe):
    n = len(vectors)
    if n < 2:
        return None
    N = len(universe)
    P_i, cat = [], [0, 0]
    for inv in universe:
        f = sum(1 for v in vectors if inv in v)
        nf = n - f
        cat[1] += f; cat[0] += nf
        P_i.append((f * (f - 1) + nf * (nf - 1)) / (n * (n - 1)))
    Pbar = sum(P_i) / N
    cat = [c / (N * n) for c in cat]
    Pe = sum(c * c for c in cat)
    return None if (1 - Pe) == 0 else round((Pbar - Pe) / (1 - Pe), 3)


def mean(xs):
    return round(st.mean(xs), 3) if xs else None


def main():
    rows = load()
    print("=" * 70)
    print("HUMAN STUDY — ADJUDICATED RESULTS (5 reviewers, within-subject)")
    print("=" * 70)
    for cond in ("Baseline", "Code-only"):
        rs = [r for r in rows if r["condition"] == cond]
        print(f"\n{cond}  (n={len(rs)} reviews)")
        print(f"  mean recall      : {mean([r['recall'] for r in rs])}")
        print(f"  mean drifts found: {mean([r['n_found'] for r in rs])}")
        print(f"  mean minutes     : {mean([r['minutes'] for r in rs])}")
        print(f"  mean confidence  : {mean([r['confidence'] for r in rs])}")

    # paired by reviewer
    byrev = {}
    for r in rows:
        byrev.setdefault(r["reviewer"], {})[r["condition"]] = r
    rec_pairs = [(v["Baseline"]["recall"], v["Code-only"]["recall"]) for v in byrev.values()
                 if "Baseline" in v and "Code-only" in v]
    min_pairs = [(v["Baseline"]["minutes"], v["Code-only"]["minutes"]) for v in byrev.values()
                 if "Baseline" in v and "Code-only" in v]
    conf_pairs = [(v["Baseline"]["confidence"], v["Code-only"]["confidence"]) for v in byrev.values()
                  if "Baseline" in v and "Code-only" in v]

    print("\nPaired (per reviewer) Baseline vs Code-only:")
    for name, pairs in [("recall", rec_pairs), ("minutes", min_pairs), ("confidence", conf_pairs)]:
        b = mean([p[0] for p in pairs]); c = mean([p[1] for p in pairs])
        W, p = wilcoxon_signed(pairs)
        print(f"  {name:<11} baseline={b}  codeonly={c}  Δ={round(b-c,3)}  Wilcoxon W={W} p={p}")

    print("\nInter-rater agreement (Fleiss kappa) per service+condition:")
    for svc in ("A", "B"):
        for cond in ("Baseline", "Code-only"):
            grp = [r["found"] for r in rows if r["service"] == svc and r["condition"] == cond]
            k = fleiss(grp, UNIVERSE[svc])
            if k is not None:
                print(f"  Service {svc} / {cond:<9} n={len(grp)}  kappa={k}")

    print("\nPer-review detail:")
    for r in sorted(rows, key=lambda x: (x["reviewer"], x["condition"])):
        print(f"  R{r['reviewer']} {r['service']}/{r['condition']:<9} "
              f"recall={round(r['recall'],2)} found={r['n_found']} "
              f"{r['minutes']}min conf={r['confidence']}")


if __name__ == "__main__":
    main()
