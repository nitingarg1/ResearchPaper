#!/usr/bin/env python3
r"""
run_study_v3.py — three-arm, multi-sample, multi-model held-out study.

Why v3 exists (each change answers a specific reviewer criticism of the v2 study):

  1. THIRD ARM A2 (chain-of-thought). v2 had only A0 (direct) and A1 (spec-first).
     A1 differs from A0 by BOTH "produce a spec" AND "emit more reasoning/tokens",
     so v2 cannot separate *specification discipline* from *generic deliberation*.
     A2 asks the model to reason step-by-step about edge cases, but WITHOUT writing
     a specification artifact. If A1 > A2, specification is the active ingredient.
     If A1 ~= A2, the effect is just "think before coding" (known CoT result).

  2. MULTI-SAMPLE (k repeats per prompt). v2 took ONE generation per prompt, so it
     had no within-condition variance and no evidence of replication. v3 draws k>=5
     independent generations per (family, arm), giving per-cell means and variance.

  3. MULTI-MODEL (--model). v2 used one assistant. v3 is run once per model so the
     analysis can report whether the ordering A0 < A2 <= A1 holds across architectures.

The HELD-OUT criteria are identical to v2 (the checker never appears in any prompt),
so any A1/A2 gain over A0 reflects discipline, not prompt copying. The checker is a
conservative regex proxy; calibrate_checker.py reports its precision/recall on a
hand-labeled sample so the instrument itself is validated.

Run:
  python run_study_v3.py --model github-copilot/claude-opus-4.8 --samples 5
  python run_study_v3.py --model github-copilot/gpt-5.4         --samples 5
  python run_study_v3.py --smoke   # 2 families x 2 samples, fast sanity check
Then:
  python analyze_v3.py runs/<model-tag>
Generations come from `opencode run` (local, no API key).
"""
from __future__ import annotations
import argparse, csv, json, os, re, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))

# (family, plain task, held-out checks). checks = robustness criteria mentioned in NO prompt.
# Identical to experiment-v2 so v3 results are directly comparable to the published run.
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

# A0: direct. A2: chain-of-thought WITHOUT a written spec. A1: spec-first.
# A2 and A1 are matched on "deliberate before coding"; they differ only in whether a
# specification artifact is produced. That contrast isolates specification discipline.
ARMS = {
    "A0": "",
    "A2": (" Before you write the code, think step by step about the edge cases and"
           " failure modes, then write the code. Do not write a specification; just"
           " reason briefly and implement."),
    "A1": (" Before you write the code, first write a short specification as comments:"
           " list the inputs, the edge cases, and the failure modes. Then implement the"
           " function so it satisfies that specification."),
}

CODE_INSTR = " Reply with only Python code in one fenced block."


def model_tag(model: str | None) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]", "-", model) if model else "default"


def gen(prompt: str, model: str | None) -> str:
    # --pure disables external plugins (e.g. skill auto-loaders) so EVERY generation
    # is a clean model call conditioned ONLY by our arm clause. Without this, an agent
    # plugin could inject edge-case/TDD discipline into the A0 baseline and silently
    # contaminate the comparison, and it does so inconsistently across models.
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions"]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt + CODE_INSTR)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=240).stdout
    except Exception as e:
        return f"# err {e}"
    m = re.search(r"```(?:python)?\n(.*?)```", out, re.S)
    return m.group(1) if m else out


def score(code: str, checks: dict) -> dict:
    return {k: bool(re.search(p, code, re.I)) for k, p in checks.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None, help="opencode model id; omit for default")
    ap.add_argument("--samples", type=int, default=5, help="independent generations per (family, arm)")
    ap.add_argument("--smoke", action="store_true", help="2 families x 2 samples")
    a = ap.parse_args()

    tasks = TASKS[:2] if a.smoke else TASKS
    k = 2 if a.smoke else a.samples
    tag = model_tag(a.model)
    outdir = os.path.join(HERE, "runs", tag)
    os.makedirs(outdir, exist_ok=True)
    logpath = os.path.join(outdir, "run-log.jsonl")
    open(logpath, "w").close()

    rows = []
    total = len(tasks) * k * len(ARMS)
    i = 0
    for fam, task, checks in tasks:
        for s in range(1, k + 1):
            tv = f"{task} (sample {s})"
            for arm, clause in ARMS.items():
                i += 1
                print(f"[{i}/{total}] {tag} {fam} s{s} {arm}", flush=True)
                code = gen(tv + clause, a.model)
                fn = os.path.join(outdir, f"{fam}_s{s}_{arm}.py")
                open(fn, "w").write(code)
                sc = score(code, checks)
                row = {"model": tag, "family": fam, "sample": s, "arm": arm,
                       "criteria": len(checks), "met": sum(sc.values())}
                rows.append(row)
                open(logpath, "a").write(json.dumps({**row, "checks": list(checks),
                                                     "detail": sc, "ts": int(time.time())}) + "\n")

    csvpath = os.path.join(outdir, "results-v3.csv")
    with open(csvpath, "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "family", "sample", "arm", "criteria", "met"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {csvpath} ({len(rows)} rows: {len(tasks)} families x {k} samples x {len(ARMS)} arms)")


if __name__ == "__main__":
    main()
