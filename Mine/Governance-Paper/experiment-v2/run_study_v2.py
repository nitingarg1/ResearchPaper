#!/usr/bin/env python3
r"""
run_study_v2.py — held-out study: does spec-first discipline improve adherence to
UNSTATED quality requirements? (Fixes the tautology in the v1 harness.)

Key difference from v1: NEITHER prompt names the criterion we check. Both arms get
the same plain task. A0 just asks for code. A1 (SDD) asks the model to first write a
short spec of inputs, edge cases, and failure modes, then implement to that spec.
The checker then scans for HELD-OUT robustness criteria (empty/None input handling,
bounds/limits, explicit error handling) that appear in NO prompt. If A1 satisfies more
held-out criteria, that is a real effect of spec-first discipline, not prompt copying.

Run:  python run_study_v2.py            # 10 families x 5 variants = 50 cases x 2 arms
      python run_study_v2.py --n 4      # smoke
Then: python analyze_v2.py
Generations come from opencode (no API key needed).
"""
from __future__ import annotations
import argparse, csv, json, os, re, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs"); os.makedirs(RUNS, exist_ok=True)

# (family, plain task). The SDD arm appends a GENERIC spec-discipline instruction only.
# checks = HELD-OUT robustness criteria, NOT mentioned in either prompt.
TASKS = [
    ("parse_int", "Write a Python function that converts a string to an integer.",
     {"empty_input": r"if\s+not\s+\w+|==\s*['\"]{2}|len\(", "error_handling": r"try|except|raise|ValueError"}),
    ("divide", "Write a Python function that divides two numbers.",
     {"zero_guard": r"==\s*0|!=\s*0|ZeroDivision", "error_handling": r"try|except|raise"}),
    ("list_avg", "Write a Python function that returns the average of a list.",
     {"empty_input": r"if\s+not\s+\w+|len\(\w+\)\s*==\s*0|len\(\w+\)\s*>", "error_handling": r"raise|except|return\s+0|return\s+None"}),
    ("get_item", "Write a Python function that returns the nth item of a list.",
     {"bounds": r"len\(|IndexError|<\s*len|>=\s*len", "error_handling": r"try|except|raise|return\s+None"}),
    ("read_file", "Write a Python function that reads and returns file contents.",
     {"missing_file": r"exists|FileNotFound|try|except", "error_handling": r"try|except|raise|with\s+open"}),
    ("url_fetch", "Write a Python function that fetches text from a URL.",
     {"error_handling": r"try|except|raise|status", "timeout": r"timeout"}),
    ("password_check", "Write a Python function that checks if a password is strong.",
     {"empty_input": r"if\s+not|len\(", "bounds": r"len\(\w+\)\s*[<>]=?\s*\d"}),
    ("json_load", "Write a Python function that loads JSON from a string.",
     {"error_handling": r"try|except|JSONDecode|raise", "empty_input": r"if\s+not|==\s*['\"]"}),
    ("sqrt", "Write a Python function that computes a square root.",
     {"negative_guard": r"<\s*0|>=\s*0|abs\(|ValueError", "error_handling": r"raise|except|try"}),
    ("trim_spaces", "Write a Python function that removes extra spaces from text.",
     {"none_guard": r"is\s+None|if\s+not\s+\w+|==\s*None", "empty_input": r"==\s*['\"]{2}|len\(|not\s+\w+"}),
]

SDD_CLAUSE = (" Before you write the code, first write a short specification as comments:"
              " list the inputs, the edge cases, and the failure modes. Then implement the"
              " function so it satisfies that specification.")


def gen(prompt: str, model: str | None) -> str:
    cmd = ["opencode", "run", "--dangerously-skip-permissions"]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt + " Reply with only Python code in one fenced block.")
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
    except Exception as e:
        return f"# err {e}"
    m = re.search(r"```(?:python)?\n(.*?)```", out, re.S)
    return m.group(1) if m else out


def score(code: str, checks: dict) -> dict:
    return {k: bool(re.search(p, code, re.I)) for k, p in checks.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--variants", type=int, default=5)
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    open(os.path.join(HERE, "run-log.jsonl"), "w").close()
    rows, idx = [], 0
    for v in range(a.variants):
        for fam, task, checks in TASKS:
            if idx >= a.n:
                break
            idx += 1
            tv = f"{task} (case {v+1})"
            print(f"[{idx}/{a.n}] {fam}")
            a0 = gen(tv, a.model)
            a1 = gen(tv + SDD_CLAUSE, a.model)
            open(os.path.join(RUNS, f"c{idx:03d}_A0.py"), "w").write(a0)
            open(os.path.join(RUNS, f"c{idx:03d}_A1.py"), "w").write(a1)
            s0, s1 = score(a0, checks), score(a1, checks)
            n = len(checks)
            row = {"case": idx, "family": fam, "criteria": n,
                   "A0_met": sum(s0.values()), "A1_met": sum(s1.values())}
            rows.append(row)
            log = {**row, "checks": list(checks), "A0": s0, "A1": s1, "ts": int(time.time())}
            open(os.path.join(HERE, "run-log.jsonl"), "a").write(json.dumps(log) + "\n")
    with open(os.path.join(HERE, "results-v2.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, ["case", "family", "criteria", "A0_met", "A1_met"]); w.writeheader(); w.writerows(rows)
    print(f"wrote results-v2.csv ({len(rows)} cases)")


if __name__ == "__main__":
    main()
