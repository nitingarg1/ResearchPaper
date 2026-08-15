#!/usr/bin/env python3
r"""
run_v6.py — STAGED spec-driven study. Tests the user's hypothesis: the framework's value may
have been hidden because prior arms gave the spec AS A ONE-SHOT PROMPT (write spec + code in one
response). The framework actually treats the spec as a SEPARATE, governing artifact: author the
spec, then run generation as a DISTINCT step that executes the approved spec.

Arms:
  A0          : direct one-shot ("build it").                       [baseline]
  A1_oneshot  : "write a spec, then implement" in ONE prompt.       [old conflated spec arm]
  A1_staged   : TWO steps, same model -
                  Step 1: produce ONLY SPEC.md (no code).
                  Step 2: a FRESH generation that READS SPEC.md and implements strictly to it,
                          creating the package. The model executes the spec; it does not
                          re-derive requirements from the task.

If A1_staged > A1_oneshot, the staging (spec as a governing artifact + separate generation) is
what matters -- which is the framework's actual claim. If they are equal, the one-shot framing
was not the problem.

Scoring: identical black-box acceptance suite as v5 (hidden interacting invariants), run against
the built package. Builds happen in isolated per-cell dirs via `opencode run --dir`.

Run:  python run_v6.py --model opencode/deepseek-v4-flash-free --samples 4
      python run_v6.py --model opencode/north-mini-code-free   --samples 4
      python run_v6.py --smoke
"""
from __future__ import annotations
import argparse, csv, importlib.util, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)

ARMS = ["A0", "A1_oneshot", "A1_staged"]

ONESHOT_SPEC_CLAUSE = (
    " Before building, first write a thorough specification (as SPEC.md) covering the data model, "
    "every public operation, every edge case, every failure mode, and how the modules interact. "
    "Then build strictly to that specification.")

# staged step 1: spec ONLY
STAGE1_SUFFIX = (
    "\n\nDo NOT write any code yet. Produce ONLY a thorough specification document named SPEC.md "
    "in the current directory. The spec must cover: the data model; every public operation and its "
    "signature; every edge case; every failure mode; the validation rules; and how the modules "
    "interact. Be precise and complete. Create only SPEC.md on disk.")

# staged step 2: implement FROM the approved spec
STAGE2_PROMPT = (
    "A reviewed and approved specification exists in SPEC.md in the current directory. Read it "
    "carefully and implement it. Build the Python package strictly and completely to that "
    "specification: honor every operation, edge case, failure mode, and validation rule it states. "
    "Do not contradict the spec. Create all code files on disk in the current directory.")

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


def run_opencode(prompt, model, celldir):
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions", "--dir", celldir]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return (p.stdout or "")[-1500:]
    except Exception as e:
        return f"# err {e}"


def build_arm(arm, task, model, cell):
    """Produce a built project in `cell` for the given arm. Returns (stdout_tail, spec_present)."""
    if arm == "A0":
        out = run_opencode(task.PROMPT + BUILD_INSTR, model, cell)
        return out, None
    if arm == "A1_oneshot":
        out = run_opencode(task.PROMPT + ONESHOT_SPEC_CLAUSE + BUILD_INSTR, model, cell)
        return out, os.path.isfile(os.path.join(cell, "SPEC.md"))
    if arm == "A1_staged":
        # Step 1: spec only
        out1 = run_opencode(task.PROMPT + STAGE1_SUFFIX, model, cell)
        spec_path = os.path.join(cell, "SPEC.md")
        spec_present = os.path.isfile(spec_path) and os.path.getsize(spec_path) > 200
        # Step 2: implement from the approved spec (fresh generation, spec governs)
        out2 = run_opencode(STAGE2_PROMPT, model, cell)
        return (out1[-500:] + " || STAGE2: " + out2[-1000:]), spec_present
    raise ValueError(arm)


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
            for arm in ARMS:
                i += 1
                cell = os.path.join(builddir, f"{t.NAME}_s{s}_{arm}")
                shutil.rmtree(cell, ignore_errors=True); os.makedirs(cell, exist_ok=True)
                print(f"[{i}/{total}] {tag} {t.NAME} s{s} {arm}", flush=True)
                out, spec_present = build_arm(arm, t, a.model, cell)
                nfiles = sum(1 for _r, _d, fs in os.walk(cell) for f in fs if f.endswith((".py", ".md")))
                detail = t.tests(cell)
                load_err = detail.pop("_load_err", None)
                load_ok = load_err is None
                met = sum(1 for v in detail.values() if v)
                row = {"model": tag, "task": t.NAME, "sample": s, "arm": arm,
                       "constraints": nconstr, "met": met, "load_ok": int(load_ok),
                       "n_files": nfiles, "spec_present": (None if spec_present is None else int(spec_present))}
                rows.append(row)
                open(logp, "a").write(json.dumps({**row, "detail": detail, "load_err": load_err,
                                                  "stdout_tail": out[-400:], "ts": int(time.time())}) + "\n")

    csvp = os.path.join(outdir, "results-v6.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "task", "sample", "arm", "constraints", "met", "load_ok", "n_files", "spec_present"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {csvp} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
