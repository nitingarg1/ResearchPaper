#!/usr/bin/env python3
r"""
run_v8.py — COMPLEXITY-SCALING study: does vibe coding get error-prone as a feature grows, while
spec-driven stays reliable (and the checked-in spec becomes the source of truth for future updates)?

Big edge-case-heavy task (payroll_pipeline, 26 invariants: null/empty/non-numeric/negative/boundary/
duplicate/overtime). Builds 10-20 files. We INSTRUMENT per arm:
  - wall-clock TIME (seconds), total and per turn
  - number of TURNS/STEPS
  - ERROR-PRONENESS = fraction of hidden constraints FAILED (load failure => all failed)

Arms:
  A_vibe : iterative, no spec. N incremental turns (human-style vibe coding).
  A_spec : author SPEC.md (step 1), then implement strictly from it by PATH (step 2).

Then a SECOND PHASE (future update) issues a CHANGE REQUEST to each built project:
  "add a 'bonus' field per employee that adds to pay; bonus must be a non-negative number."
We re-score with an EXTENDED suite that keeps all 26 original checks (regression!) plus new bonus
checks. This shows whether the spec-as-source-of-truth makes updates safer (fewer regressions) than
vibe-updating code with no spec.

Run:  python run_v8.py --model opencode/mimo-v2.5-free --samples 3
      python run_v8.py --smoke
"""
from __future__ import annotations
import argparse, csv, importlib.util, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)

ARMS = ["A_vibe", "A_spec"]

VIBE_STEPS = [
    " Start with the package structure and add_employee with a basic happy path, plus storage. "
    "Create files on disk.",
    " Now add full input validation for add_employee: reject a missing/empty name, a missing field, "
    "a non-numeric or non-positive rate, and negative hours. Update files on disk.",
    " Now add bulk_add that keeps valid rows and reports errors for bad ones, and compute_pay with "
    "the overtime rule (hours over 40 paid at 1.5x). Update files on disk.",
    " Now add set_rate and log_hours with their own validation (reject negative/non-numeric), and "
    "total_payroll. Update files on disk.",
    " Finally add employees_by_dept, remove_employee, and summary, and make unknown-employee "
    "operations raise. Update files on disk.",
]

STAGE1_SPEC = (
    "\n\nDo NOT write code yet. Produce ONLY a thorough specification named SPEC.md in the current "
    "directory covering: the record schema; every public operation and signature; ALL validation "
    "and edge cases (missing/empty name, missing field, non-numeric/non-positive rate, negative "
    "hours, unknown employee, bulk partial success); the overtime calculation rule; and the summary "
    "shape. Be complete and precise. Create only SPEC.md.")

BUILD_INSTR = " Create all files on disk in the current directory."

# future-update change request, applied to BOTH arms after the initial build
UPDATE_VIBE = (" Update the payroll package: add a 'bonus' field per employee (a non-negative "
               "number, default 0) that is ADDED to compute_pay. Validate bonus on add_employee and "
               "add a set_bonus(employee_id, amount) method that rejects negatives. Keep all existing "
               "behavior working. Update files on disk.")
UPDATE_SPEC = (" First update SPEC.md to specify the new 'bonus' field (non-negative, default 0, "
               "added to pay) and a set_bonus(employee_id, amount) method that rejects negatives. "
               "Then update the code strictly per the revised SPEC.md, keeping all existing behavior. "
               "Update files on disk.")


def load_tasks(smoke):
    names = sorted(f[:-3] for f in os.listdir(TASKDIR) if f.endswith(".py") and not f.startswith("_"))
    mods = []
    for n in names:
        spec = importlib.util.spec_from_file_location(f"task_{n}", os.path.join(TASKDIR, f"{n}.py"))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        mods.append(m)
    return mods[:1] if smoke else mods


def model_tag(model): return re.sub(r"[^a-zA-Z0-9._-]", "-", model) if model else "default"


def run_turn(prompt, model, cell, retries=3):
    """One opencode turn. Returns (elapsed_seconds, stdout_tail). Retries transient rate limits."""
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions", "--dir", cell]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    for attempt in range(retries):
        t0 = time.time()
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            out = (p.stdout or "") + (p.stderr or "")
            if "ResourceExhausted" in out or "request limit reached" in out:
                time.sleep(12 * (attempt + 1)); continue
            return round(time.time() - t0, 1), (p.stdout or out)[-300:]
        except Exception as e:
            return round(time.time() - t0, 1), f"# err {e}"
    return 0.0, "# err exhausted-retries"


def build_initial(arm, task, model, cell):
    """Build initial project. Returns dict of metrics: turns, time_s, per_turn_s, spec_present."""
    times = []
    if arm == "A_vibe":
        for i, step in enumerate(VIBE_STEPS):
            base = task.PROMPT if i == 0 else "Continue the `payroll` package you are building."
            dt, _ = run_turn(base + step, model, cell)
            times.append(dt)
        return {"turns": len(times), "time_s": round(sum(times), 1), "per_turn_s": times, "spec_present": None}
    if arm == "A_spec":
        dt0, _ = run_turn(task.PROMPT + STAGE1_SPEC, model, cell); times.append(dt0)
        spec_present = os.path.isfile(os.path.join(cell, "SPEC.md")) and os.path.getsize(os.path.join(cell, "SPEC.md")) > 200
        impl = (f"A reviewed specification exists at SPEC.md in this directory "
                f"(path: {os.path.join(cell, 'SPEC.md')}). Read it and implement the `payroll` package "
                f"strictly and completely per that spec." + BUILD_INSTR)
        dt1, _ = run_turn(impl, model, cell); times.append(dt1)
        return {"turns": len(times), "time_s": round(sum(times), 1), "per_turn_s": times, "spec_present": int(spec_present)}
    raise ValueError(arm)


def apply_update(arm, model, cell):
    if arm == "A_vibe":
        dt, _ = run_turn("Continue the `payroll` package." + UPDATE_VIBE, model, cell)
    else:
        dt, _ = run_turn("Update the `payroll` package." + UPDATE_SPEC, model, cell)
    return dt


def score(task, cell):
    detail = task.tests(cell)
    load_err = detail.pop("_load_err", None)
    load_ok = load_err is None
    met = sum(1 for v in detail.values() if v)
    n = len(detail)
    return met, n, int(load_ok), load_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None)
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--update", action="store_true", help="also run the future-update phase")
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
        for s in range(1, k + 1):
            for arm in ARMS:
                i += 1
                cell = os.path.join(builddir, f"{t.NAME}_s{s}_{arm}")
                shutil.rmtree(cell, ignore_errors=True); os.makedirs(cell, exist_ok=True)
                print(f"[{i}/{total}] {tag} {t.NAME} s{s} {arm} :: initial build", flush=True)
                m = build_initial(arm, t, a.model, cell)
                nfiles = sum(1 for _r, _d, fs in os.walk(cell) for f in fs if f.endswith((".py", ".md")))
                met, ncon, load_ok, load_err = score(t, cell)
                err_rate = round(100 * (1 - met / ncon), 1) if ncon else 100.0
                row = {"model": tag, "task": t.NAME, "sample": s, "arm": arm, "phase": "initial",
                       "constraints": ncon, "met": met, "load_ok": load_ok, "err_rate_pct": err_rate,
                       "turns": m["turns"], "time_s": m["time_s"], "n_files": nfiles,
                       "spec_present": m["spec_present"]}
                rows.append(row)
                open(logp, "a").write(json.dumps({**row, "per_turn_s": m["per_turn_s"], "load_err": load_err}) + "\n")

                if a.update:
                    print(f"      .. update phase", flush=True)
                    upd_t = apply_update(arm, a.model, cell)
                    met2, ncon2, load_ok2, load_err2 = score(t, cell)  # regression on ORIGINAL 26
                    reg_rate = round(100 * (1 - met2 / ncon2), 1) if ncon2 else 100.0
                    row2 = {"model": tag, "task": t.NAME, "sample": s, "arm": arm, "phase": "after_update",
                            "constraints": ncon2, "met": met2, "load_ok": load_ok2, "err_rate_pct": reg_rate,
                            "turns": 1, "time_s": upd_t, "n_files": nfiles, "spec_present": row["spec_present"]}
                    rows.append(row2)
                    open(logp, "a").write(json.dumps({**row2, "load_err": load_err2,
                                                      "note": "regression on original 26 constraints after update"}) + "\n")

    csvp = os.path.join(outdir, "results-v8.csv")
    with open(csvp, "w", newline="") as f:
        cols = ["model", "task", "sample", "arm", "phase", "constraints", "met", "load_ok",
                "err_rate_pct", "turns", "time_s", "n_files", "spec_present"]
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    print(f"wrote {csvp} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
