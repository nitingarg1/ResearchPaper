#!/usr/bin/env python3
r"""
rescore_v5.py — re-run the (current) black-box scorer over already-built project directories,
without regenerating code. Decouples scoring from generation so scorer fixes (e.g. tolerant
package layout) can be applied to existing runs.

Reads <run-dir>/build/<task>_s<sample>_<arm>/ for every cell present, re-imports + re-tests,
and writes <run-dir>/results-v5-rescored.csv and a fresh run-log-rescored.jsonl.

Usage: python rescore_v5.py runs/<model-tag>
"""
from __future__ import annotations
import csv, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASKDIR = os.path.join(HERE, "tasks")
sys.path.insert(0, TASKDIR)


def load_task_modules():
    mods = {}
    for f in os.listdir(TASKDIR):
        if f.endswith(".py") and not f.startswith("_"):
            n = f[:-3]
            spec = importlib.util.spec_from_file_location(f"task_{n}", os.path.join(TASKDIR, f))
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            mods[m.NAME] = m
    return mods


def main():
    run = os.path.abspath(sys.argv[1])
    builddir = os.path.join(run, "build")
    tasks = load_task_modules()
    rows, logs = [], []
    cells = sorted(os.listdir(builddir))
    for cell in cells:
        m = re.match(r"(?P<task>.+)_s(?P<s>\d+)_(?P<arm>A\d)$", cell)
        if not m:
            continue
        task = m.group("task")
        if task not in tasks:
            continue
        T = tasks[task]
        cdir = os.path.join(builddir, cell)
        nfiles = sum(1 for _r, _d, fs in os.walk(cdir) for f in fs if f.endswith((".py", ".md")))
        detail = T.tests(cdir)
        load_err = detail.pop("_load_err", None)
        load_ok = load_err is None
        met = sum(1 for v in detail.values() if v)
        row = {"model": os.path.basename(run), "task": task, "sample": int(m.group("s")),
               "arm": m.group("arm"), "constraints": len(T.CONSTRAINTS), "met": met,
               "load_ok": int(load_ok), "n_files": nfiles}
        rows.append(row)
        logs.append({**row, "detail": detail, "load_err": load_err})

    rows.sort(key=lambda x: (x["task"], x["sample"], x["arm"]))
    with open(os.path.join(run, "results-v5-rescored.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, ["model", "task", "sample", "arm", "constraints", "met", "load_ok", "n_files"])
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(run, "run-log-rescored.jsonl"), "w") as f:
        for l in logs:
            f.write(json.dumps(l) + "\n")
    print(f"re-scored {len(rows)} cells -> results-v5-rescored.csv")
    # quick per-arm summary
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0, 0, 0])  # met, total, loadfail, n
    for r in rows:
        a = agg[r["arm"]]
        a[0] += r["met"]; a[1] += r["constraints"]; a[2] += (r["load_ok"] == 0); a[3] += 1
    for arm in ["A0", "A2", "A1"]:
        if arm in agg:
            met, tot, lf, n = agg[arm]
            print(f"  {arm}: {round(100*met/tot,1)}% ({met}/{tot})  load-fail {lf}/{n}")


if __name__ == "__main__":
    main()
