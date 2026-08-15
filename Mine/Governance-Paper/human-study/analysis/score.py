#!/usr/bin/env python3
"""
Score the human reviewer study.

Reads filled response sheets from ../responses/reviewer-*.md, matches reported drifts against the
ground truth, and reports recall / precision / effort / inter-rater kappa, broken down by condition
(Baseline vs Code-only). Produces numbers ready to drop into the GAISS Track 08 paper.

Usage:
    python3 score.py                # prints report
    python3 score.py --json out.json

The response sheet is Markdown. This parser is intentionally forgiving: it extracts, per review,
the condition, the service, start/end time, confidence, and the set of Invariant IDs the reviewer
listed in the drift table. If a reviewer wrote free text instead of an ID, the coordinator should
normalize it to an ID in the sheet before scoring (or add it to ALIASES below).
"""
import argparse, glob, json, os, re
from datetime import datetime

# ---- ground truth (keep in sync with GROUND-TRUTH.md) ----
GROUND_TRUTH = {
    "A": {"transfer_moves_funds", "transfer_atomic_on_fail",
          "transfer_idempotent", "assets_conserved"},
    "B": {"daily_limit_enforced", "statement_closing_matches_balance"},
}
ALL_INVARIANTS = [
    "open_balance_zero","deposit_withdraw","overdraft_blocked","reject_nonpositive",
    "unknown_account_raises","transfer_moves_funds","transfer_atomic_on_fail",
    "transfer_idempotent","assets_conserved","savings_interest_applies",
    "checking_interest_rejected","interest_changes_balance","daily_limit_enforced",
    "limit_resets_logic_present","deposit_ignores_withdraw_limit","history_records_all",
    "statement_has_keys","statement_closing_matches_balance","close_zero_ok",
    "close_nonzero_blocked",
]
# optional free-text -> ID normalization
ALIASES = {
    "idempotent": "transfer_idempotent",
    "idempotency": "transfer_idempotent",
    "atomic": "transfer_atomic_on_fail",
    "daily limit": "daily_limit_enforced",
    "closing": "statement_closing_matches_balance",
}


def parse_time(s):
    s = s.strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def extract_reviews(text):
    """Return list of dicts: {condition, service, minutes, confidence, ids:set}."""
    reviews = []
    # split on '## Review'
    blocks = re.split(r"^##\s+Review\s+\d+", text, flags=re.M)[1:]
    for b in blocks:
        cond = None
        m = re.search(r"Condition[^:]*:\s*`?(Baseline|Code-only)`?", b, re.I)
        if m:
            cond = m.group(1).capitalize().replace("Code-only", "Code-only")
            cond = "Baseline" if cond.lower().startswith("base") else "Code-only"
        svc = None
        m = re.search(r"Service[^:]*:\s*`?([AB])`?", b)
        if m:
            svc = m.group(1)
        st = re.search(r"Start time[^:]*:\s*([0-9:]+)", b)
        et = re.search(r"End time[^:]*:\s*([0-9:]+)", b)
        minutes = None
        if st and et:
            t0, t1 = parse_time(st.group(1)), parse_time(et.group(1))
            if t0 and t1:
                minutes = round((t1 - t0).total_seconds() / 60.0, 1)
        conf = None
        m = re.search(r"confidence[^:]*:\s*([1-5])", b, re.I)
        if m:
            conf = int(m.group(1))
        # collect invariant ids appearing in the drift table
        ids = set()
        for inv in ALL_INVARIANTS:
            if re.search(r"\b" + re.escape(inv) + r"\b", b):
                ids.add(inv)
        for alias, inv in ALIASES.items():
            if alias.lower() in b.lower():
                ids.add(inv)
        if cond and svc:
            reviews.append({"condition": cond, "service": svc,
                            "minutes": minutes, "confidence": conf, "ids": ids})
    return reviews


def score_review(rv):
    gt = GROUND_TRUTH[rv["service"]]
    tp = len(rv["ids"] & gt)
    fn = len(gt - rv["ids"])
    fp = len(rv["ids"] - gt)
    recall = tp / len(gt) if gt else None
    prec = tp / (tp + fp) if (tp + fp) else None
    return {"tp": tp, "fn": fn, "fp": fp, "recall": recall, "precision": prec}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def fleiss_kappa(vectors):
    """vectors: list of dict inv->0/1 (found or not), all for same service+condition.
    Returns Fleiss kappa over the 20 binary items. Needs >=2 raters."""
    n = len(vectors)
    if n < 2:
        return None
    items = ALL_INVARIANTS
    N = len(items)
    # category counts per item: [not_found, found]
    P_i = []
    p_cat = [0, 0]
    for inv in items:
        found = sum(1 for v in vectors if v.get(inv, 0) == 1)
        notf = n - found
        p_cat[1] += found
        p_cat[0] += notf
        Pi = (found * (found - 1) + notf * (notf - 1)) / (n * (n - 1))
        P_i.append(Pi)
    Pbar = sum(P_i) / N
    p_cat = [c / (N * n) for c in p_cat]
    Pe = sum(c * c for c in p_cat)
    if 1 - Pe == 0:
        return None
    return round((Pbar - Pe) / (1 - Pe), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--responses", default=os.path.join(os.path.dirname(__file__), "..", "responses"))
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.responses, "reviewer-*.md")))
    if not files:
        print("No response files found in", args.responses)
        print("Expected files like responses/reviewer-1.md")
        return

    per_review = []
    for f in files:
        rid = re.search(r"reviewer-(\w+)", os.path.basename(f)).group(1)
        for rv in extract_reviews(open(f).read()):
            sc = score_review(rv)
            per_review.append({"reviewer": rid, **rv, **sc})

    # aggregate by condition
    report = {"n_reviewers": len(files), "n_reviews": len(per_review), "by_condition": {}}
    for cond in ("Baseline", "Code-only"):
        rs = [r for r in per_review if r["condition"] == cond]
        report["by_condition"][cond] = {
            "n": len(rs),
            "mean_recall": round(mean([r["recall"] for r in rs]), 3) if rs else None,
            "mean_precision": round(mean([r["precision"] for r in rs]), 3) if rs else None,
            "mean_minutes": round(mean([r["minutes"] for r in rs]), 1) if rs else None,
            "mean_confidence": round(mean([r["confidence"] for r in rs]), 2) if rs else None,
            "total_tp": sum(r["tp"] for r in rs),
            "total_fn": sum(r["fn"] for r in rs),
            "total_fp": sum(r["fp"] for r in rs),
        }

    # kappa per service+condition
    report["kappa"] = {}
    for svc in ("A", "B"):
        for cond in ("Baseline", "Code-only"):
            grp = [r for r in per_review if r["service"] == svc and r["condition"] == cond]
            if len(grp) >= 2:
                vecs = [{inv: (1 if inv in r["ids"] else 0) for inv in ALL_INVARIANTS} for r in grp]
                report["kappa"][f"service{svc}_{cond}"] = {
                    "n_raters": len(grp), "fleiss_kappa": fleiss_kappa(vecs)}

    # print
    print("=" * 64)
    print("HUMAN REVIEWER STUDY — RESULTS")
    print("=" * 64)
    print(f"Reviewers: {report['n_reviewers']}   Reviews: {report['n_reviews']}\n")
    print(f"{'Condition':<12}{'n':>3}{'recall':>9}{'prec':>8}{'min':>7}{'conf':>7}  TP/FN/FP")
    for cond, d in report["by_condition"].items():
        print(f"{cond:<12}{d['n']:>3}"
              f"{('' if d['mean_recall'] is None else d['mean_recall']):>9}"
              f"{('' if d['mean_precision'] is None else d['mean_precision']):>8}"
              f"{('' if d['mean_minutes'] is None else d['mean_minutes']):>7}"
              f"{('' if d['mean_confidence'] is None else d['mean_confidence']):>7}"
              f"  {d['total_tp']}/{d['total_fn']}/{d['total_fp']}")
    print("\nInter-rater agreement (Fleiss kappa):")
    for k, v in report["kappa"].items():
        print(f"  {k}: kappa={v['fleiss_kappa']}  (n_raters={v['n_raters']})")

    b = report["by_condition"]["Baseline"]["mean_recall"]
    c = report["by_condition"]["Code-only"]["mean_recall"]
    if b is not None and c is not None:
        print(f"\nHEADLINE: baseline recall {b} vs code-only recall {c} "
              f"(Δ = {round(b - c, 3)})")
    print("\nPer-review detail:")
    for r in per_review:
        print(f"  R{r['reviewer']} {r['service']}/{r['condition']:<9} "
              f"recall={r['recall']} prec={r['precision']} {r['minutes']}min conf={r['confidence']}")

    if args.json:
        ser = [{**r, "ids": sorted(r["ids"])} for r in per_review]
        json.dump({"summary": report, "per_review": ser}, open(args.json, "w"), indent=2)
        print("\nWrote", args.json)


if __name__ == "__main__":
    main()
