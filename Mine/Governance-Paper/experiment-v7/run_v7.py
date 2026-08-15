#!/usr/bin/env python3
r"""
run_v7.py — vibe-coding vs spec-execute-by-path, on a LARGE (10-20 file) multi-entity task.

Refines the protocol per the user's direction:
  * Tasks are big enough that ONE prompt cannot specify them (5 entities, ~22 invariants).
  * VIBE arm = MULTI-STEP iterative prompts (like a human vibe-coding), no spec.
  * SPEC arm = the model AUTHORS SPEC.md, then is given the FILESYSTEM PATH to that spec and told
    to read+execute it (spec governs a separate generation step -- not spec inlined in the prompt).
  * SPEC+VIBE arm = author spec, then iterate, each turn told to continue per SPEC.md at <path>.
Arms are TURN-MATCHED (vibe gets N turns; spec-vibe gets 1 spec turn + N impl turns).

Scoring: hidden black-box acceptance suite (22 interacting invariants) against the built package.
Builds happen in isolated per-cell dirs via `opencode run --dir`. Subsequent turns in the same
cell see prior files, so multi-turn accumulates. nemotron is rate-limited; we retry transient
ResourceExhausted errors with backoff.

Run:  python run_v7.py --model opencode/nemotron-3-ultra-free --samples 4
      python run_v7.py --smoke
"""
from __future__ import annotations
import argparse, csv, importlib.util, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)

ARMS = ["A_vibe", "A_spec", "A_specvibe"]

# Iterative vibe steps (no spec). Each is a separate turn in the same cell; later turns extend
# the files created by earlier turns. Deliberately incremental, the way a human vibe-codes.
VIBE_STEPS = [
    " Start by building the core package structure and the basic entities (users, projects, tasks) "
    "with create_user, create_project, create_task, and task_detail. Create files on disk.",
    " Now add membership and permissions: add_member, and enforce that only project members can "
    "create tasks, assign tasks, or comment. Update the files on disk.",
    " Now add the task status workflow: set_status with statuses todo/in_progress/done and only "
    "legal transitions, plus assign_task with member validation. Update the files on disk.",
    " Now add labels and comments: add_label, attach_label, add_comment, and list_tasks with an "
    "optional status filter. Update the files on disk.",
    " Finally add delete_project with cascading deletion of the project's tasks, comments, and "
    "labels, and make sure referential integrity errors are raised. Update the files on disk.",
]

STAGE1_SPEC = (
    "\n\nDo NOT write any code yet. Produce ONLY a thorough specification document named SPEC.md "
    "in the current directory covering: the entities and their data models; every public operation "
    "and its signature; the permission rules; the status workflow and legal transitions; the "
    "cascade-delete behavior; all validation and referential-integrity rules. Be complete and "
    "precise. Create only SPEC.md.")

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


def run_opencode(prompt, model, celldir, retries=4):
    """Run one opencode turn in celldir. Retries transient rate-limit (ResourceExhausted)."""
    cmd = ["opencode", "run", "--pure", "--dangerously-skip-permissions", "--dir", celldir]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    for attempt in range(retries):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            out = (p.stdout or "") + (p.stderr or "")
            if "ResourceExhausted" in out or "request limit reached" in out:
                time.sleep(15 * (attempt + 1))
                continue
            return p.stdout[-1200:] if p.stdout else out[-400:]
        except Exception as e:
            time.sleep(8 * (attempt + 1))
            last = f"# err {e}"
    return locals().get("last", "# err exhausted-retries")


def build_arm(arm, task, model, cell):
    spec_path = os.path.join(cell, "SPEC.md")
    if arm == "A_vibe":
        logs = []
        for i, step in enumerate(VIBE_STEPS):
            base = task.PROMPT if i == 0 else "Continue the `tracker` package you are building."
            logs.append(run_opencode(base + step, model, cell))
        return " || ".join(l[-200:] for l in logs), None

    if arm == "A_spec":
        run_opencode(task.PROMPT + STAGE1_SPEC, model, cell)
        present = os.path.isfile(spec_path) and os.path.getsize(spec_path) > 200
        impl = (f"A reviewed specification exists at the file SPEC.md in this directory "
                f"(path: {spec_path}). Read that file and implement it completely and strictly: "
                f"build the `tracker` Python package honoring every entity, operation, permission, "
                f"status transition, cascade rule, and validation it specifies." + BUILD_INSTR)
        out = run_opencode(impl, model, cell)
        return out, present

    if arm == "A_specvibe":
        run_opencode(task.PROMPT + STAGE1_SPEC, model, cell)
        present = os.path.isfile(spec_path) and os.path.getsize(spec_path) > 200
        logs = []
        for i, step in enumerate(VIBE_STEPS):
            ref = (f" Follow the approved specification in the file SPEC.md (path: {spec_path}); "
                   f"implement this part strictly per that spec.")
            base = ("Begin implementing the `tracker` package per the approved SPEC.md."
                    if i == 0 else "Continue implementing the `tracker` package per the approved SPEC.md.")
            logs.append(run_opencode(base + step + ref, model, cell))
        return ("SPEC ok=" + str(present) + " || " + " || ".join(l[-150:] for l in logs)), present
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
                                                  "stdout_tail": out[-300:], "ts": int(time.time())}) + "\n")

    csvp = os.path.join(outdir, "results-v7.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "task", "sample", "arm", "constraints", "met", "load_ok", "n_files", "spec_present"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {csvp} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
