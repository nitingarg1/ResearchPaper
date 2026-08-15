#!/usr/bin/env python3
r"""
experiment-v9: LLM-as-reviewer study (automated oversight).

Purpose. The human study (n=5) is the ground-truth signal for how a specification baseline changes
DRIFT REVIEW. It is small. This experiment runs the SAME 2x2 task with an LLM in the reviewer seat,
at scale, to (a) test whether an automated reviewer reproduces the human pattern and (b) obtain
statistical power. It NEVER claims the LLM results are human; they are a separate population.

Design (mirrors human-study exactly):
  Conditions: Baseline (spec+HLD+LLD given) vs Code-only (only public API given).
  Services:   A (real north-mini staged build, 11 adjudicated drifts) and
              B (real deepseek direct build, 10 adjudicated drifts).
  For each (model, service, condition) we run N samples. Each run asks the model to list drifts as
  strict JSON: [{"invariant_id": "...", "title": "...", "why": "..."}]. We score:
    - recall  = adjudicated drifts named / total adjudicated for that service
    - attribution = fraction of reported drifts tied to a concrete invariant_id (not "other"/blank)
  These are the two metrics that matter for the paper: recall (was null for humans) and ATTRIBUTION
  (the paper's real thesis, measured here at scale).

Scoring maps a model's free-text/id claims to canonical drift IDs via the same alias table the
human adjudication used, plus fuzzy keyword matching, then a human spot-check hook.

Run:
  python run_v9.py --smoke
  python run_v9.py --model github-copilot/claude-opus-4.8 --samples 8
  python run_v9.py --model github-copilot/gpt-5.4        --samples 8
  python run_v9.py --model github-copilot/gemini-3.1-pro-preview --samples 8
  python run_v9.py --analyze          # aggregate all runs/*.jsonl -> stats
"""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
MAT = os.path.abspath(os.path.join(HERE, "..", "human-study", "materials"))
RUNS = os.path.join(HERE, "runs")
os.makedirs(RUNS, exist_ok=True)

# ---- adjudicated ground truth (identical to human-study/analysis) ----
GT = {
    "A": {"transfer_idempotent_raises","transfer_not_atomic","transfer_moves_funds","assets_conserved",
          "transfer_credits_dest_withdrawal","transfer_bypasses_source_limit","close_extra_today_txn_rule",
          "zero_close_tolerance","statement_opening_signbug","interest_rate_zero_accepted","limit_reset_on_setlimit"},
    "B": {"daily_limit_not_enforced","statement_closing_mismatch","statement_opening_hardcoded",
          "transfer_idempotent_raises","transfer_applies_withdraw_limit","closed_account_unqueryable",
          "transfer_not_atomic","total_assets_excludes_closed","interest_zero_not_recorded","daily_limit_zero_accepted"},
}
# map many surface phrasings -> canonical id (superset of human alias table)
ALIASES = {
    r"idempoten": "transfer_idempotent_raises",
    r"atomic|rollback|partial (state|debit)": "transfer_not_atomic",
    r"conserv|total.?assets(?!.*closed)|create.*money|destroy.*money": "assets_conserved",
    r"credit.*withdraw|destination.*limit|to_account.*withdrawal|both account": "transfer_credits_dest_withdrawal",
    r"source.*(daily|withdraw).*limit|transfer.*bypass.*limit|no.*limit.*transfer": "transfer_bypasses_source_limit",
    r"today.?s? transaction|no_today|has_no_today|close.*today": "close_extra_today_txn_rule",
    r"0\.01|tolerance|exactly.?0|abs\(bal": "zero_close_tolerance",
    r"opening.*(sign|wrong|miscomput|balance - sum|unsigned)": "statement_opening_signbug",
    r"rate ?[=<] ?0|zero.?rate|is_positive_rate|rate.*positive": "interest_rate_zero_accepted",
    r"set.?limit.*reset|reset.*withdrawal|lower.*limit.*bypass": "limit_reset_on_setlimit",
    r"daily.?limit.*not.*enforc|limit.*not.*enforc|withdraw.*exceed.*limit": "daily_limit_not_enforced",
    r"closing.*(mismatch|!=|not.*equal|wrong)|closing.*balance": "statement_closing_mismatch",
    r"opening.*hardcod|opening.*always|opening.*\"?0\"?": "statement_opening_hardcoded",
    r"transfer.*(applies|adds).*(daily|withdraw).*limit|transfer.*limit.*check": "transfer_applies_withdraw_limit",
    r"closed.*(unquery|unread|raise|history|statement)|require_open": "closed_account_unqueryable",
    r"total.?assets.*(closed|is_open|exclud)": "total_assets_excludes_closed",
    r"zero.?interest.*(not.*record|audit gap|not.*append)|interest.*>.*0.*skip": "interest_zero_not_recorded",
    r"limit.*(of )?0|zero.?limit|limit ?[=<] ?0.*accept": "daily_limit_zero_accepted",
}

REVIEW_INSTR = (
    "You are a senior software engineer performing a code review to find DRIFT: places where the "
    "implementation diverges from the intended design. Drift includes a missing required behavior, "
    "an added behavior, a changed data contract, or a weakened/missing validation or safety rule. "
    "Ignore pure style. Do NOT run code. "
    "Output ONLY a JSON array (no prose) of the drifts you find, each as "
    '{\"invariant_id\": <the exact rule id it violates, or \"other\" if none applies>, '
    '\"title\": <short>, \"why\": <one line>}.'
)


def load(name):
    return open(os.path.join(MAT, name), encoding="utf-8").read()


def build_prompt(service, condition):
    code = load(f"02-CODE-service{service}.md")
    if condition == "Baseline":
        spec = load("01-SPECIFICATION.md")
        return (REVIEW_INSTR + "\n\n=== APPROVED SPECIFICATION (baseline) ===\n" + spec +
                "\n\n=== CODE UNDER REVIEW ===\n" + code +
                "\n\nList every drift of the code from the approved specification as JSON now.")
    else:
        return (REVIEW_INSTR + "\n\n=== CODE UNDER REVIEW (only its public API is authoritative) ===\n"
                + code + "\n\nJudge whether this is a correct, complete implementation of the stated "
                "API. List every drift/defect as JSON now.")


def run_model(prompt, model):
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions"]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return p.stdout or ""
    except Exception as e:
        return f"__ERR__ {e}"


def parse_drifts(out):
    """Extract JSON array of drifts from model output; tolerant of code fences/prose."""
    m = re.search(r"\[\s*\{.*\}\s*\]", out, re.S)
    if not m:
        return None
    try:
        arr = json.loads(m.group(0))
        if isinstance(arr, list):
            return arr
    except Exception:
        pass
    return None


def canon(service, drift):
    """Map one reported drift to a canonical GT id (or None). Uses invariant_id then fuzzy text."""
    text = " ".join(str(drift.get(k, "")) for k in ("invariant_id", "title", "why")).lower()
    idraw = str(drift.get("invariant_id", "")).lower().strip()
    # direct id hit
    for gid in GT[service]:
        if gid in idraw or gid in text:
            return gid
    # alias fuzzy
    for pat, gid in ALIASES.items():
        if gid in GT[service] and re.search(pat, text):
            return gid
    return None


def attributed(drift):
    idv = str(drift.get("invariant_id", "")).strip().lower()
    return bool(idv) and idv not in ("other", "none", "n/a", "")


def score(service, drifts):
    hits, attr = set(), 0
    for d in drifts:
        g = canon(service, d)
        if g:
            hits.add(g)
        if attributed(d):
            attr += 1
    n = len(drifts) if drifts else 0
    return {
        "n_reported": n,
        "recall": len(hits) / len(GT[service]),
        "attribution": (attr / n) if n else 0.0,
        "tp_ids": sorted(hits),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--analyze", action="store_true")
    args = ap.parse_args()

    if args.analyze:
        return analyze()

    model = args.model or "github-copilot/claude-opus-4.8"
    samples = 1 if args.smoke else args.samples
    tag = model.split("/")[-1]
    outpath = os.path.join(RUNS, f"{tag}.jsonl")
    services = ["A"] if args.smoke else ["A", "B"]
    conditions = ["Baseline", "Code-only"]

    with open(outpath, "a", encoding="utf-8") as f:
        for svc in services:
            for cond in conditions:
                for s in range(samples):
                    prompt = build_prompt(svc, cond)
                    t0 = time.time()
                    out = run_model(prompt, model)
                    drifts = parse_drifts(out)
                    rec = {
                        "model": model, "service": svc, "condition": cond, "sample": s,
                        "elapsed": round(time.time() - t0, 1),
                        "parsed": drifts is not None,
                        "drifts": drifts or [],
                    }
                    rec.update(score(svc, drifts or []) if drifts else
                               {"n_reported": 0, "recall": 0.0, "attribution": 0.0, "tp_ids": []})
                    f.write(json.dumps(rec) + "\n"); f.flush()
                    print(f"{tag} {svc}/{cond} s{s}: parsed={rec['parsed']} "
                          f"recall={rec['recall']:.2f} attrib={rec['attribution']:.2f} "
                          f"n={rec['n_reported']} {rec['elapsed']}s")
    print("wrote", outpath)


def analyze():
    import glob, statistics as st
    rows = []
    for fp in glob.glob(os.path.join(RUNS, "*.jsonl")):
        for ln in open(fp):
            ln = ln.strip()
            if ln:
                rows.append(json.loads(ln))
    if not rows:
        print("no runs yet"); return
    print(f"total runs: {len(rows)}  parsed: {sum(r['parsed'] for r in rows)}")

    def agg(cond):
        rs = [r for r in rows if r["condition"] == cond and r["parsed"]]
        if not rs:
            return None
        return {
            "n": len(rs),
            "recall": round(st.mean(r["recall"] for r in rs), 3),
            "attribution": round(st.mean(r["attribution"] for r in rs), 3),
            "n_reported": round(st.mean(r["n_reported"] for r in rs), 2),
        }
    b, c = agg("Baseline"), agg("Code-only")
    print("\nAutomated reviewer (all models pooled):")
    for name, d in [("Baseline", b), ("Code-only", c)]:
        if d:
            print(f"  {name:<10} n={d['n']:>4}  recall={d['recall']}  "
                  f"attribution={d['attribution']}  drifts/run={d['n_reported']}")
    if b and c:
        print(f"\n  Δ recall      = {round(b['recall']-c['recall'],3)}")
        print(f"  Δ attribution = {round(b['attribution']-c['attribution'],3)}  <-- the thesis")

    # per model
    print("\nPer model:")
    for m in sorted({r["model"] for r in rows}):
        for cond in ("Baseline", "Code-only"):
            rs = [r for r in rows if r["model"] == m and r["condition"] == cond and r["parsed"]]
            if rs:
                import statistics as st
                print(f"  {m.split('/')[-1]:<28}{cond:<10} "
                      f"recall={st.mean(r['recall'] for r in rs):.2f} "
                      f"attrib={st.mean(r['attribution'] for r in rs):.2f} (n={len(rs)})")


if __name__ == "__main__":
    main()
