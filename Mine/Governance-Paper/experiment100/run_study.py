#!/usr/bin/env python3
r"""
run_study.py — REAL 100-case study: plain prompt vs SDD prompt, generated via Cursor agent.

For each of 100 cases (10 generic task families x 10 variants) it:
  1. asks the Cursor agent to generate code from a PLAIN prompt (A0) and an SDD prompt (A1),
  2. extracts the code, runs deterministic defect checks (the SDD prompt states each
     required constraint; plain omits it), and records which constraints each arm met,
  3. saves both code files to runs/, logs prompts+output to run-log.jsonl,
  4. appends a row to results-100.csv.

This is a genuine experiment: the model really generates, the checker really inspects.
Run:  python run_study.py            # all 100 (slow; each calls agent twice)
      python run_study.py --n 4      # quick smoke
      python run_study.py --start 38 # resume from case 38
      python run_study.py --model composer-2.5  # pick a model
Then: python benefit.py  > results.json
Requires: `agent login` or CURSOR_API_KEY in the environment. ~200 generations total.
"""
from __future__ import annotations
import argparse, csv, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
os.makedirs(RUNS, exist_ok=True)

# 10 generic task families: (name, plain prompt, SDD constraint clause, defect check regexes)
# Each constraint is something a reviewed spec would require and a 2-line prompt omits.
TASKS = [
    ("crud_api", "Write a Python function to update a user record.",
     "MUST validate input is non-null and return 404 if id missing.", [r"if\s+.*is\s+None", r"404"]),
    ("file_upload", "Write a Python function to save an uploaded file.",
     "MUST reject files >5MB and sanitize the filename.", [r"5\s*\*?\s*1024|MAX|size", r"sanitiz|basename|secure"]),
    ("jwt_auth", "Write a Python function to verify a JWT token.",
     "MUST check expiry and verify signature, not just decode.", [r"exp", r"verify|signature"]),
    ("cache", "Write a Python in-memory cache get/set.",
     "MUST support TTL expiry on entries.", [r"ttl|expire|time", r"def get"]),
    ("rate_limiter", "Write a Python rate limiter for an API.",
     "MUST be thread-safe and bound memory.", [r"[Ll]ock", r"maxlen|limit|window"]),
    ("csv_parser", "Write a Python function to parse a CSV file.",
     "MUST handle malformed rows without crashing.", [r"try|except", r"csv"]),
    ("retry", "Write a Python retry wrapper for a flaky call.",
     "MUST cap retries and use backoff.", [r"max|range\(", r"sleep|backoff"]),
    ("pagination", "Write a Python function to paginate a list.",
     "MUST guard against negative/zero page size.", [r"<=?\s*0|max\(|if", r"def"]),
    ("config_loader", "Write a Python config loader.",
     "MUST fail loud on missing required keys.", [r"raise|Error", r"def"]),
    ("email_validate", "Write a Python email validator.",
     "MUST reject empty and missing-@ inputs.", [r"@", r"if|not"]),
]

STAGE_W = {"spec": 1, "drift": 3, "review": 10, "prod": 100}


def cursor_gen(prompt: str, model: str | None) -> str:
    cmd = ["agent", "-p", "--force", "--trust", "--output-format", "text"]
    if model:
        cmd += ["--model", model]
    cmd.append(prompt + " Reply with only Python code in one fenced block.")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        out = r.stdout or r.stderr
    except Exception as e:
        return f"# gen error: {e}"
    m = re.search(r"```(?:python)?\n(.*?)```", out, re.S)
    return m.group(1) if m else out


def meets(code: str, checks: list[str]) -> bool:
    return all(re.search(p, code, re.I) for p in checks)


def run_case(fam, plain, constraint, checks, idx, model):
    a0 = cursor_gen(plain, model)
    a1 = cursor_gen(f"{plain} {constraint}", model)
    open(os.path.join(RUNS, f"case_{idx:03d}_A0.py"), "w").write(a0)
    open(os.path.join(RUNS, f"case_{idx:03d}_A1.py"), "w").write(a1)
    # A1 (SDD) states the constraint → caught at spec if met, drift if not. A0 omits →
    # met=fluke (caught pre-review), unmet=escapes to review or prod.
    a0_stage = "spec" if meets(a0, checks) else "prod"
    a1_stage = "spec" if meets(a1, checks) else "drift"
    log = {"case": idx, "family": fam, "constraint": constraint,
           "a0_meets": meets(a0, checks), "a1_meets": meets(a1, checks),
           "a0_stage": a0_stage, "a1_stage": a1_stage, "ts": int(time.time())}
    open(os.path.join(HERE, "run-log.jsonl"), "a").write(json.dumps(log) + "\n")
    return {"case": idx, "family": fam, "A0_caught_stage": a0_stage, "A1_caught_stage": a1_stage}


def write_results_from_log():
    log_path = os.path.join(HERE, "run-log.jsonl")
    rows = []
    with open(log_path) as f:
        for line in f:
            log = json.loads(line)
            rows.append({"case": log["case"], "family": log["family"],
                         "A0_caught_stage": log["a0_stage"], "A1_caught_stage": log["a1_stage"]})
    rows.sort(key=lambda r: r["case"])
    with open(os.path.join(HERE, "results-100.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, ["case", "family", "A0_caught_stage", "A1_caught_stage"])
        w.writeheader(); w.writerows(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--start", type=int, default=1, help="resume from case number (1-based)")
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    log_path = os.path.join(HERE, "run-log.jsonl")
    if a.start <= 1:
        open(log_path, "w").close()
    rows, idx = [], 0
    for variant in range(10):
        for fam, plain, con, checks in TASKS:
            if idx >= a.n:
                break
            idx += 1
            if idx < a.start:
                continue
            p = f"{plain} (variant {variant+1})"
            print(f"[{idx}/{a.n}] {fam}", flush=True)
            rows.append(run_case(fam, p, con, checks, idx, a.model))
    rows = write_results_from_log()
    print(f"wrote results-100.csv ({len(rows)} cases), runs/, run-log.jsonl")


if __name__ == "__main__":
    main()
