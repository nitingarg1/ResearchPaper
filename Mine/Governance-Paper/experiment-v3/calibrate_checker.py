#!/usr/bin/env python3
r"""
calibrate_checker.py — validate the regex checker against human judgment (reviewer #4).

The held-out criteria are scored by regex, which can both MISS a correct implementation
written in an unexpected form (false negative) and OVER-CREDIT a token that does not
amount to real handling, e.g. a bare `except: pass` (false positive). A p ~ 1e-8 claim
cannot rest on an uncalibrated instrument. This script:

  1. `template`  — samples N (program, criterion) pairs across families/arms and writes
                   a CSV with the regex verdict + a blank `human` column and the code path.
  2. `score`     — after a human fills `human` in {0,1}, computes precision, recall, F1,
                   accuracy, and Cohen's kappa of the regex against the human gold labels.

Usage:
  python calibrate_checker.py template runs/<model-tag> --n 60
  # ... open checker-labels.csv, read each file, set human=1 if the criterion is TRULY met
  python calibrate_checker.py score runs/<model-tag>
"""
from __future__ import annotations
import argparse, csv, json, os, random, re
import pandas as pd

# mirror the checker so we can recompute the regex verdict per (code, criterion)
from run_study_v3 import TASKS
CHECKS = {fam: checks for fam, _task, checks in TASKS}


def regex_verdict(code: str, pattern: str) -> int:
    return int(bool(re.search(pattern, code, re.I)))


def template(d: str, n: int):
    rows = []
    files = [f for f in os.listdir(d) if f.endswith(".py")]
    random.seed(13)
    random.shuffle(files)
    for fn in files:
        m = re.match(r"(?P<fam>.+)_s(?P<s>\d+)_(?P<arm>A\d)\.py$", fn)
        if not m:
            continue
        fam = m.group("fam")
        if fam not in CHECKS:
            continue
        code = open(os.path.join(d, fn)).read()
        for cname, pat in CHECKS[fam].items():
            rows.append({"file": fn, "family": fam, "arm": m.group("arm"),
                         "criterion": cname, "regex": regex_verdict(code, pat), "human": ""})
            if len(rows) >= n:
                break
        if len(rows) >= n:
            break
    out = os.path.join(d, "checker-labels.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, ["file", "family", "arm", "criterion", "regex", "human"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {out} with {len(rows)} pairs to label. "
          f"Read each file under {d}, set human=1 if the criterion is genuinely satisfied, else 0.")


def score(d: str):
    df = pd.read_csv(os.path.join(d, "checker-labels.csv"))
    df = df[df["human"].apply(lambda x: str(x).strip() in {"0", "1"})]
    if df.empty:
        print("No human labels found. Fill the `human` column with 0/1 first.")
        return
    y = df["human"].astype(int).values
    yhat = df["regex"].astype(int).values
    tp = int(((yhat == 1) & (y == 1)).sum()); fp = int(((yhat == 1) & (y == 0)).sum())
    fn = int(((yhat == 0) & (y == 1)).sum()); tn = int(((yhat == 0) & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    f1 = (2 * prec * rec / (prec + rec)) if prec and rec else None
    acc = (tp + tn) / len(y)
    po = acc
    pe = (((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / (len(y) ** 2))
    kappa = (po - pe) / (1 - pe) if pe != 1 else None
    out = {"n_labeled": int(len(y)), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
           "precision": round(prec, 3) if prec is not None else None,
           "recall": round(rec, 3) if rec is not None else None,
           "f1": round(f1, 3) if f1 is not None else None,
           "accuracy": round(acc, 3),
           "cohens_kappa": round(kappa, 3) if kappa is not None else None}
    json.dump(out, open(os.path.join(d, "checker-calibration.json"), "w"), indent=2)
    print(json.dumps(out, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["template", "score"])
    ap.add_argument("dir")
    ap.add_argument("--n", type=int, default=60)
    a = ap.parse_args()
    d = os.path.abspath(a.dir)
    (template if a.mode == "template" else score)(d, *( (a.n,) if a.mode=="template" else () ))


if __name__ == "__main__":
    main()
