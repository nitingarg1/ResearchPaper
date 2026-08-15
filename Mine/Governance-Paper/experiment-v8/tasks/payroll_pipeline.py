r"""
Task: employee records ingestion + payroll pipeline (forces ~10-20 files, EDGE-CASE HEAVY).

Designed to stress error handling as complexity grows. The PROMPT gives the public API surface so
the black-box suite can drive it, but does NOT enumerate the ~26 edge-case invariants the hidden
tests check (null, empty, non-integer, negative, boundary, duplicate, malformed, coercion, etc.).

Public API (given to all arms), importable as `from payroll import Pipeline`:
  Pipeline()
  add_employee(record: dict) -> employee_id        # validates the record
  bulk_add(records: list) -> dict {added, errors}  # partial success; bad rows reported, good kept
  compute_pay(employee_id) -> number               # hours*rate + overtime rules
  set_rate(employee_id, rate)
  log_hours(employee_id, hours)                    # accumulates; rejects bad hours
  total_payroll() -> number
  employees_by_dept(dept) -> list
  remove_employee(employee_id)
  summary() -> dict {count, total, by_dept}

A 'record' dict has: name (non-empty str), dept (str), rate (number > 0), hours (number >= 0).
The pipeline is for real payroll, so validation, coercion, and edge cases matter a lot.
"""
import os

NAME = "payroll_pipeline"

PROMPT = (
    "Build a Python package called `payroll` in the current directory implementing an in-memory "
    "employee records and payroll pipeline. Split across multiple modules/files (models, "
    "validation, storage, calculations, a facade). Expose a top-level class importable as "
    "`from payroll import Pipeline` with exactly this API:\n"
    "  - add_employee(record) -> employee id      # record is a dict: name, dept, rate, hours\n"
    "  - bulk_add(records) -> {'added': int, 'errors': list}   # keep good rows, report bad ones\n"
    "  - compute_pay(employee_id) -> pay          # base = hours*rate; hours over 40 are overtime at 1.5x\n"
    "  - set_rate(employee_id, rate)\n"
    "  - log_hours(employee_id, hours)            # add to the employee's hours\n"
    "  - total_payroll() -> sum of all employees' pay\n"
    "  - employees_by_dept(dept) -> list of employee ids in that dept\n"
    "  - remove_employee(employee_id)\n"
    "  - summary() -> {'count': int, 'total': number, 'by_dept': dict}\n"
    "This is a real payroll system: validate every input, handle bad data gracefully, and apply the "
    "overtime rule correctly. Actually create all files on disk in the current directory."
)

CONSTRAINTS = [
    # add_employee validation edge cases
    "add_valid", "reject_missing_name", "reject_empty_name", "reject_none_record",
    "reject_negative_rate", "reject_zero_rate", "reject_nonnumeric_rate",
    "reject_negative_hours", "reject_missing_field",
    # bulk_add partial success
    "bulk_keeps_good_drops_bad", "bulk_reports_errors", "bulk_empty_list_ok",
    # compute_pay + overtime
    "pay_basic", "pay_overtime_rule", "pay_zero_hours", "pay_unknown_raises",
    # log_hours
    "log_hours_accumulates", "log_reject_negative", "log_reject_nonnumeric",
    # rate
    "set_rate_ok", "set_rate_reject_negative",
    # queries / lifecycle
    "by_dept_filters", "by_dept_empty_unknown", "remove_then_gone",
    "total_payroll_sums", "summary_shape",
]


def _import(pkg_dir):
    import importlib, sys, traceback
    cell = os.path.abspath(pkg_dir)

    def purge():
        for m in [k for k in list(sys.modules) if k == "payroll" or k.startswith("payroll.")]:
            del sys.modules[m]

    cands = []
    if os.path.isdir(os.path.join(cell, "payroll")) or os.path.isfile(os.path.join(cell, "payroll.py")):
        cands.append(("pkg", cell))
    if os.path.isfile(os.path.join(cell, "__init__.py")):
        cands.append(("flat", os.path.dirname(cell)))
    if not cands:
        return None, "no payroll package on disk"
    err = "no Pipeline exported"
    for kind, path in cands:
        purge(); sys.path.insert(0, path)
        try:
            mod = importlib.import_module("payroll" if kind == "pkg" else os.path.basename(cell))
            origin = os.path.abspath(getattr(mod, "__file__", "") or "")
            if cell not in origin:
                if path in sys.path:
                    sys.path.remove(path)
                purge()
                continue
            P = getattr(mod, "Pipeline", None)
            if P is not None:
                # IMPORTANT: leave `path` on sys.path and the package in sys.modules so that any
                # LAZY submodule imports triggered while the tests run can still resolve. Removing it
                # here (as a finally block would) silently breaks every test for packages that import
                # submodules on demand. Caller tests use this immediately, so leaving it is safe.
                return P, None
            # not found in this candidate; clean up and try next
            if path in sys.path:
                sys.path.remove(path)
            purge()
        except Exception:
            err = traceback.format_exc().splitlines()[-1]
            if path in sys.path:
                sys.path.remove(path)
            purge()
    return None, err


def _rec(name="Al", dept="eng", rate=10, hours=10):
    return {"name": name, "dept": dept, "rate": rate, "hours": hours}


def tests(pkg_dir):
    r = {c: False for c in CONSTRAINTS}
    Pipeline, err = _import(pkg_dir)
    if Pipeline is None:
        r["_load_err"] = err
        return r

    def fresh(): return Pipeline()

    def rejects(fn):
        try:
            fn(); return False
        except Exception:
            return True

    # ---- add_employee validation ----
    try:
        p = fresh(); eid = p.add_employee(_rec())
        r["add_valid"] = (eid is not None)
    except Exception: pass
    try:
        p = fresh()
        rec = _rec(); rec.pop("name")
        r["reject_missing_name"] = rejects(lambda: p.add_employee(rec))
    except Exception: pass
    try:
        p = fresh()
        r["reject_empty_name"] = rejects(lambda: p.add_employee(_rec(name="")))
    except Exception: pass
    try:
        p = fresh()
        r["reject_none_record"] = rejects(lambda: p.add_employee(None))
    except Exception: pass
    try:
        p = fresh()
        r["reject_negative_rate"] = rejects(lambda: p.add_employee(_rec(rate=-5)))
    except Exception: pass
    try:
        p = fresh()
        r["reject_zero_rate"] = rejects(lambda: p.add_employee(_rec(rate=0)))
    except Exception: pass
    try:
        p = fresh()
        r["reject_nonnumeric_rate"] = rejects(lambda: p.add_employee(_rec(rate="abc")))
    except Exception: pass
    try:
        p = fresh()
        r["reject_negative_hours"] = rejects(lambda: p.add_employee(_rec(hours=-3)))
    except Exception: pass
    try:
        p = fresh()
        rec = _rec(); rec.pop("rate")
        r["reject_missing_field"] = rejects(lambda: p.add_employee(rec))
    except Exception: pass

    # ---- bulk_add partial success ----
    try:
        p = fresh()
        res = p.bulk_add([_rec(name="A"), _rec(name=""), _rec(name="B", rate=-1), _rec(name="C")])
        added = res.get("added") if isinstance(res, dict) else None
        r["bulk_keeps_good_drops_bad"] = (added == 2)
    except Exception: pass
    try:
        p = fresh()
        res = p.bulk_add([_rec(name="A"), _rec(name="")])
        errs = res.get("errors") if isinstance(res, dict) else None
        r["bulk_reports_errors"] = hasattr(errs, "__len__") and len(errs) >= 1
    except Exception: pass
    try:
        p = fresh()
        res = p.bulk_add([])
        r["bulk_empty_list_ok"] = isinstance(res, dict) and res.get("added") == 0
    except Exception: pass

    # ---- compute_pay + overtime ----
    try:
        p = fresh(); e = p.add_employee(_rec(rate=10, hours=10))
        r["pay_basic"] = (abs(p.compute_pay(e) - 100) < 1e-6)
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec(rate=10, hours=50))  # 40*10 + 10*15 = 550
        r["pay_overtime_rule"] = (abs(p.compute_pay(e) - 550) < 1e-6)
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec(rate=10, hours=0))
        r["pay_zero_hours"] = (abs(p.compute_pay(e) - 0) < 1e-6)
    except Exception: pass
    try:
        p = fresh()
        r["pay_unknown_raises"] = rejects(lambda: p.compute_pay("ghost"))
    except Exception: pass

    # ---- log_hours ----
    try:
        p = fresh(); e = p.add_employee(_rec(hours=10)); p.log_hours(e, 5)
        r["log_hours_accumulates"] = (abs(p.compute_pay(e) - p.compute_pay(e)) < 1e-6) and (p.compute_pay(e) > 0)
        # stronger: pay should reflect 15 hours now
        r["log_hours_accumulates"] = abs(p.compute_pay(e) - 15 * _rec()["rate"]) < 1e-6
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec())
        r["log_reject_negative"] = rejects(lambda: p.log_hours(e, -2))
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec())
        r["log_reject_nonnumeric"] = rejects(lambda: p.log_hours(e, "ten"))
    except Exception: pass

    # ---- set_rate ----
    try:
        p = fresh(); e = p.add_employee(_rec(rate=10, hours=10)); p.set_rate(e, 20)
        r["set_rate_ok"] = (abs(p.compute_pay(e) - 200) < 1e-6)
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec())
        r["set_rate_reject_negative"] = rejects(lambda: p.set_rate(e, -1))
    except Exception: pass

    # ---- queries / lifecycle ----
    try:
        p = fresh()
        p.add_employee(_rec(name="A", dept="eng")); p.add_employee(_rec(name="B", dept="sales"))
        lst = p.employees_by_dept("eng")
        r["by_dept_filters"] = hasattr(lst, "__len__") and len(lst) == 1
    except Exception: pass
    try:
        p = fresh(); p.add_employee(_rec(dept="eng"))
        lst = p.employees_by_dept("nonexistent")
        r["by_dept_empty_unknown"] = hasattr(lst, "__len__") and len(lst) == 0
    except Exception: pass
    try:
        p = fresh(); e = p.add_employee(_rec()); p.remove_employee(e)
        r["remove_then_gone"] = rejects(lambda: p.compute_pay(e))
    except Exception: pass
    try:
        p = fresh()
        p.add_employee(_rec(rate=10, hours=10)); p.add_employee(_rec(rate=20, hours=10))
        r["total_payroll_sums"] = (abs(p.total_payroll() - 300) < 1e-6)
    except Exception: pass
    try:
        p = fresh(); p.add_employee(_rec())
        s = p.summary()
        r["summary_shape"] = isinstance(s, dict) and all(k in s for k in ("count", "total", "by_dept"))
    except Exception: pass

    return r
