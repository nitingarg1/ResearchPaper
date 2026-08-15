#!/usr/bin/env python3
r"""
run_v4.py — complex multi-constraint study with HIDDEN EXECUTABLE TEST SUITES.

Why v4 (addresses the user's challenge to v3): v3 used toy single-function tasks where
"think step by step" (A2) trivially finds the 1-2 edge cases, so specification (A1) had no
room to add value and A1 ~= A2. v4 tests the regime the GOVERNANCE FRAMEWORK actually claims
to help: larger tasks with MANY INTERACTING constraints that a single ad-hoc reasoning pass
tends to drop but a written specification might pin down.

Three design rules, each defending a reviewer attack:
  * HELD-OUT CONSTRAINTS. The plain task says WHAT to build, never lists the specific
    edge-case constraints the hidden tests check. So no arm can copy the answer key.
  * A1 GETS NO ANSWERS EITHER. The spec arm is asked to WRITE a thorough spec generically
    (inputs, edge cases, failure modes, interactions) and implement to it. It must DERIVE
    the constraints itself. The fair question is then: does producing a spec make the model
    surface more interacting constraints than chain-of-thought does?
  * EXECUTABLE SCORING. Each constraint is a hidden pytest-style assertion run against the
    generated code. Pass/fail is objective — no regex, no LLM judge, nothing to calibrate.
    Code that does not import/parse scores 0 on every constraint (non-running code satisfies
    nothing) and is logged as a load failure so we can separate "crashed" from "missed".

Arms:
  A0 = direct ("write it")
  A2 = chain-of-thought, NO written spec ("reason about edge cases/interactions, then code")
  A1 = specification-first ("write a thorough spec, then implement to it")

Run:  python run_v4.py --model github-copilot/claude-opus-4.8 --samples 5
      python run_v4.py --model github-copilot/gpt-5.4         --samples 5
      python run_v4.py --smoke           # 1 task x 1 sample, fast
Then: python analyze_v4.py runs/<model-tag>
"""
from __future__ import annotations
import argparse, csv, importlib.util, json, os, re, subprocess, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)

ARMS = {
    "A0": "",
    "A2": (" Before writing code, think step by step about the edge cases, the failure modes,"
           " and how the requirements interact. Do not write a specification document; reason"
           " briefly, then implement."),
    "A1": (" Before writing code, first write a thorough specification as comments: list the"
           " inputs, the outputs, every edge case, every failure mode, and how the requirements"
           " interact with each other. Then implement strictly to that specification."),
}
CODE_INSTR = " Reply with only a single self-contained Python module in one fenced code block."


def load_tasks(smoke: bool):
    names = sorted(f[:-3] for f in os.listdir(TASKDIR) if f.endswith(".py") and not f.startswith("_"))
    mods = []
    for n in names:
        spec = importlib.util.spec_from_file_location(f"task_{n}", os.path.join(TASKDIR, f"{n}.py"))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        mods.append(m)
    return mods[:1] if smoke else mods


def model_tag(model): return re.sub(r"[^a-zA-Z0-9._-]", "-", model) if model else "default"


def gen(prompt, model):
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions"]
    if model: cmd += ["-m", model]
    cmd.append(prompt + CODE_INSTR)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=360).stdout
    except Exception as e:
        return f"# err {e}"
    m = re.search(r"```(?:python)?\n(.*?)```", out, re.S)
    return m.group(1) if m else out


def import_generated(code, modname):
    """Import generated code as a module from a string. Returns (module|None, error|None)."""
    path = os.path.join(HERE, "runs", "_tmp", f"{modname}.py")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(code)
    try:
        spec = importlib.util.spec_from_file_location(modname, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m, None
    except Exception:
        return None, traceback.format_exc().splitlines()[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None)
    ap.add_argument("--samples", type=int, default=5)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()

    tasks = load_tasks(a.smoke)
    k = 1 if a.smoke else a.samples
    tag = model_tag(a.model)
    outdir = os.path.join(HERE, "runs", tag); os.makedirs(outdir, exist_ok=True)
    logp = os.path.join(outdir, "run-log.jsonl"); open(logp, "w").close()

    rows = []
    total = len(tasks) * k * len(ARMS)
    i = 0
    for t in tasks:
        nconstr = len(t.CONSTRAINTS)
        for s in range(1, k + 1):
            for arm, clause in ARMS.items():
                i += 1
                print(f"[{i}/{total}] {tag} {t.NAME} s{s} {arm}", flush=True)
                code = gen(t.PROMPT + clause, a.model)
                codedir = os.path.join(outdir, "code"); os.makedirs(codedir, exist_ok=True)
                open(os.path.join(codedir, f"{t.NAME}_s{s}_{arm}.py"), "w").write(code)
                mod, err = import_generated(code, f"{t.NAME}_s{s}_{arm}")
                if mod is None:
                    detail = {c: False for c in t.CONSTRAINTS}
                    load_ok = False
                else:
                    try:
                        detail = t.tests(mod)          # {constraint_name: bool}
                    except Exception:
                        detail = {c: False for c in t.CONSTRAINTS}
                    load_ok = True
                met = sum(1 for v in detail.values() if v)
                row = {"model": tag, "task": t.NAME, "sample": s, "arm": arm,
                       "constraints": nconstr, "met": met, "load_ok": int(load_ok)}
                rows.append(row)
                open(logp, "a").write(json.dumps({**row, "detail": detail,
                                                  "load_err": err, "ts": int(time.time())}) + "\n")

    csvp = os.path.join(outdir, "results-v4.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "task", "sample", "arm", "constraints", "met", "load_ok"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {csvp} ({len(rows)} rows: {len(tasks)} tasks x {k} samples x {len(ARMS)} arms)")


if __name__ == "__main__":
    main()
