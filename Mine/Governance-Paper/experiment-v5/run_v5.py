#!/usr/bin/env python3
r"""
run_v5.py — multi-file project study. Tests whether specification-first beats chain-of-thought
on tasks too large to fully specify in one prompt (the model must build a multi-module package
and hold many interacting invariants across files).

Difference from v4: the model BUILDS FILES ON DISK in a clean per-cell working directory
(opencode runs in that dir, --pure, can write files). Scoring is BLACK-BOX: a hidden
acceptance suite imports the built package's public API and drives it through behaviors.
File/module structure is the model's choice; only observable behavior is scored. Code that
cannot be imported / lacks the API scores 0 and is logged as a load failure.

Arms (identical contrast to v3/v4):
  A0 = direct ("build it")
  A2 = chain-of-thought, NO written spec ("reason about edge cases/interactions, then build")
  A1 = specification-first ("write a thorough spec across the modules, then build to it")

Run:  python run_v5.py --model opencode/deepseek-v4-flash-free --samples 4
      python run_v5.py --model opencode/north-mini-code-free   --samples 4
      python run_v5.py --smoke
"""
from __future__ import annotations
import argparse, csv, importlib.util, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)

ARMS = {
    "A0": "",
    "A2": (" Before building, think step by step about the edge cases, the failure modes, and "
           "how the components and requirements interact across the modules. Do not write a "
           "specification document; reason briefly, then build."),
    "A1": (" Before building, first write a thorough specification (as a SPEC.md or module "
           "docstrings) covering the data model, every public operation, every edge case, every "
           "failure mode, and how the modules interact. Then build strictly to that specification."),
}
BUILD_INSTR = " Create all files on disk in the current directory."


def load_tasks(smoke):
    names = sorted(f[:-3] for f in os.listdir(TASKDIR) if f.endswith(".py") and not f.startswith("_"))
    mods = []
    for n in names:
        spec = importlib.util.spec_from_file_location(f"task_{n}", os.path.join(TASKDIR, f"{n}.py"))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        mods.append(m)
    return mods[:1] if smoke else mods


def model_tag(model): return re.sub(r"[^a-zA-Z0-9._-]", "-", model) if model else "default"


def build_in_dir(prompt, model, workdir):
    """Run opencode with --dir=workdir so the model writes files INTO workdir (opencode resolves
    paths against its --dir workspace root, NOT the process cwd). Returns stdout tail for logging."""
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions", "--dir", workdir]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt + BUILD_INSTR)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return (p.stdout or "")[-2000:]
    except Exception as e:
        return f"# err {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None)
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()

    tasks = load_tasks(a.smoke)
    k = 1 if a.smoke else a.samples
    tag = model_tag(a.model)
    outdir = os.path.join(HERE, "runs", tag); os.makedirs(outdir, exist_ok=True)
    builddir = os.path.join(outdir, "build"); os.makedirs(builddir, exist_ok=True)
    logp = os.path.join(outdir, "run-log.jsonl"); open(logp, "w").close()

    rows = []
    total = len(tasks) * k * len(ARMS)
    i = 0
    for t in tasks:
        nconstr = len(t.CONSTRAINTS)
        for s in range(1, k + 1):
            for arm, clause in ARMS.items():
                i += 1
                cell = os.path.join(builddir, f"{t.NAME}_s{s}_{arm}")
                shutil.rmtree(cell, ignore_errors=True); os.makedirs(cell, exist_ok=True)
                print(f"[{i}/{total}] {tag} {t.NAME} s{s} {arm}", flush=True)
                out = build_in_dir(t.PROMPT + clause, a.model, cell)
                # count files the model produced
                nfiles = sum(1 for _r, _d, fs in os.walk(cell) for f in fs if f.endswith(".py") or f.endswith(".md"))
                detail = t.tests(cell)                       # black-box acceptance suite
                load_err = detail.pop("_load_err", None)
                load_ok = load_err is None
                met = sum(1 for v in detail.values() if v)
                row = {"model": tag, "task": t.NAME, "sample": s, "arm": arm,
                       "constraints": nconstr, "met": met, "load_ok": int(load_ok), "n_files": nfiles}
                rows.append(row)
                open(logp, "a").write(json.dumps({**row, "detail": detail, "load_err": load_err,
                                                  "stdout_tail": out[-400:], "ts": int(time.time())}) + "\n")

    csvp = os.path.join(outdir, "results-v5.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "task", "sample", "arm", "constraints", "met", "load_ok", "n_files"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {csvp} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
