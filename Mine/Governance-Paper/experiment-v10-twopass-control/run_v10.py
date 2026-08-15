#!/usr/bin/env python3
r"""
experiment-v10: TWO-PASS CONTROL for the delivery-mode result.

The reviewer objection to v6: A1_staged runs the model TWICE (author spec, then implement), while
A0/A1_oneshot run it once. So the staged gain (weak model: 23.8% -> 45.0%) might be a SECOND-PASS
effect, not a SPECIFICATION effect. This experiment isolates them by adding a two-pass arm that
gets a second pass but NO specification.

Arms (all on the SAME bank_service task + hidden acceptance suite as v6):
  A0            : single direct generation.                                  [1 pass, no spec]
  A_twopass     : generate, then a FRESH second pass that only says          [2 passes, no spec]
                  "review and improve your implementation" (no spec authored).
  A1_staged     : author SPEC.md, then a fresh pass implements from it.      [2 passes, spec]

Logic:
  If A1_staged > A_twopass  -> the SPECIFICATION causes the gain (thesis holds).
  If A1_staged ~= A_twopass -> the gain was just a second pass (thesis undermined; report honestly).

Reuses v6's task (tasks/bank_service.py) and its black-box scorer.

Run:
  python run_v10.py --smoke
  python run_v10.py --model opencode/north-mini-code-free --samples 6
  python run_v10.py --analyze
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
V6 = os.path.abspath(os.path.join(HERE, "..", "experiment-v6"))
TASKDIR = os.path.join(V6, "tasks")
sys.path.insert(0, TASKDIR)
# task is selectable; default to the payroll task (reliable-with-headroom on mimo per v7/v8)
_V8TASK = os.path.abspath(os.path.join(HERE, "..", "experiment-v8", "tasks"))
sys.path.insert(0, _V8TASK)
TASK = None  # bound in main() from --task

RUNS = os.path.join(HERE, "runs")
os.makedirs(RUNS, exist_ok=True)
ARMS = ["A0", "A_twopass", "A1_staged"]

BUILD_INSTR = " Actually create all files on disk in the current directory."
STAGE1_SPEC = ("\n\nDo NOT write code yet. Produce ONLY a thorough specification document named "
               "SPEC.md covering the data model, every public operation and signature, every edge "
               "case, every failure mode, validation rules, and module interactions. Create only "
               "SPEC.md on disk.")
STAGE2_IMPL = ("A reviewed and approved specification exists in SPEC.md in the current directory. "
               "Read it carefully and implement it strictly and completely: honor every operation, "
               "edge case, failure mode, and validation rule. Create all code files on disk.")
# two-pass, NO spec: a generic 'improve' second pass (the control)
IMPROVE_2ND = ("Review your implementation in the current directory for correctness, edge cases, "
               "and robustness, and improve it. Fix any bugs and handle any missing cases. Update "
               "the files on disk in place.")


def run_oc(prompt, model, celldir):
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions", "--dir", celldir]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return (p.stdout or "")[-1200:]
    except Exception as e:
        return f"__ERR__ {e}"


def build(arm, model, cell):
    if arm == "A0":
        run_oc(TASK.PROMPT + BUILD_INSTR, model, cell)
    elif arm == "A_twopass":
        run_oc(TASK.PROMPT + BUILD_INSTR, model, cell)      # pass 1: build
        run_oc(IMPROVE_2ND, model, cell)                     # pass 2: improve (NO spec)
    elif arm == "A1_staged":
        run_oc(TASK.PROMPT + STAGE1_SPEC, model, cell)       # pass 1: spec only
        run_oc(STAGE2_IMPL, model, cell)                     # pass 2: implement from spec
    else:
        raise ValueError(arm)


def score(cell):
    r = TASK.tests(cell)
    passed = sum(1 for k, v in r.items() if v is True)
    total = len(TASK.CONSTRAINTS)
    return passed, total, {k: v for k, v in r.items() if not k.startswith("_")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="opencode/north-mini-code-free")
    ap.add_argument("--samples", type=int, default=6)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--analyze", action="store_true")
    ap.add_argument("--task", default="payroll_pipeline")
    a = ap.parse_args()
    if a.analyze:
        return analyze()
    global TASK
    import importlib
    TASK = importlib.import_module(a.task)

    samples = 1 if a.smoke else a.samples
    tag = a.model.split("/")[-1]
    outpath = os.path.join(RUNS, f"{tag}.jsonl")
    builddir = os.path.join(HERE, "build", tag)   # per-MODEL dir: avoid cross-process collision
    os.makedirs(builddir, exist_ok=True)

    with open(outpath, "a", encoding="utf-8") as f:
        for arm in ARMS:
            for s in range(samples):
                cell = os.path.join(builddir, f"bank_{arm}_s{s}")
                shutil.rmtree(cell, ignore_errors=True)
                os.makedirs(cell, exist_ok=True)
                t0 = time.time()
                build(arm, a.model, cell)
                passed, total, detail = score(cell)
                rec = {"model": a.model, "arm": arm, "sample": s,
                       "passed": passed, "total": total, "rate": round(passed / total, 3),
                       "elapsed": round(time.time() - t0, 1), "detail": detail}
                f.write(json.dumps(rec) + "\n"); f.flush()
                print(f"{tag} {arm} s{s}: {passed}/{total} ({rec['rate']:.2f}) {rec['elapsed']}s")
    print("wrote", outpath)


def analyze():
    import glob, statistics as st
    rows = []
    for fp in glob.glob(os.path.join(RUNS, "*.jsonl")):
        for ln in open(fp):
            if ln.strip():
                rows.append(json.loads(ln))
    if not rows:
        print("no runs"); return
    print(f"runs: {len(rows)}")
    for m in sorted({r["model"] for r in rows}):
        print(f"\nModel {m}:")
        arms = {}
        for arm in ARMS:
            rs = [r["rate"] for r in rows if r["model"] == m and r["arm"] == arm]
            if rs:
                arms[arm] = st.mean(rs)
                print(f"  {arm:<12} mean rate={st.mean(rs):.3f}  n={len(rs)}  "
                      f"(min {min(rs):.2f} max {max(rs):.2f})")
        if "A1_staged" in arms and "A_twopass" in arms:
            d = arms["A1_staged"] - arms["A_twopass"]
            print(f"  >>> staged - twopass = {d:+.3f}  "
                  f"({'SPEC causes gain' if d>0.03 else 'gain is just 2nd pass' if abs(d)<=0.03 else 'twopass better'})")
        if "A_twopass" in arms and "A0" in arms:
            print(f"  >>> twopass - direct  = {arms['A_twopass']-arms['A0']:+.3f} (pure 2nd-pass effect)")


if __name__ == "__main__":
    main()
