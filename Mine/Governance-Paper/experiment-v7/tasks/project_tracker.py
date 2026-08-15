r"""
Task: multi-entity project-tracker service (forces ~10-20 files).

Big enough that ONE prompt cannot fully specify it: 5 entities (User, Project, Task, Comment,
Label), each with its own model + validation + storage, plus a facade with cross-entity rules
(membership, assignment, status workflow, cascading delete, permissions). The PROMPT gives the
public facade API (so the black-box suite can drive it) but does NOT enumerate the ~22 interacting
invariants the hidden tests check.

Public API (given to all arms), importable as `from tracker import Tracker`:
  create_user(name) -> uid
  create_project(owner_uid, name) -> pid
  add_member(pid, uid)                         # only owner can add; members can be assigned tasks
  create_task(pid, title, creator_uid) -> tid  # creator must be a project member
  assign_task(tid, uid)                        # assignee must be a project member
  set_status(tid, status)                      # status in {todo, in_progress, done}; legal transitions only
  add_comment(tid, uid, text) -> cid           # commenter must be a project member
  add_label(pid, name) -> lid
  attach_label(tid, lid)
  list_tasks(pid, status=None) -> list
  delete_project(pid)                          # cascades: removes its tasks, comments, labels
  task_detail(tid) -> dict
"""
import os

NAME = "project_tracker"

PROMPT = (
    "Build a Python package called `tracker` in the current directory implementing an in-memory "
    "multi-entity project tracker. It has Users, Projects, Tasks, Comments, and Labels. Split the "
    "work across multiple modules/files (a model + validation + storage per entity is reasonable, "
    "plus a facade). Expose a top-level class importable as `from tracker import Tracker` with "
    "exactly this API:\n"
    "  - create_user(name) -> user id\n"
    "  - create_project(owner_uid, name) -> project id\n"
    "  - add_member(pid, uid)                  # only the project owner may add members\n"
    "  - create_task(pid, title, creator_uid) -> task id   # creator must be a project member\n"
    "  - assign_task(tid, uid)                 # assignee must be a project member\n"
    "  - set_status(tid, status)               # 'todo'|'in_progress'|'done'; only legal transitions\n"
    "  - add_comment(tid, uid, text) -> comment id          # commenter must be a project member\n"
    "  - add_label(pid, name) -> label id\n"
    "  - attach_label(tid, lid)\n"
    "  - list_tasks(pid, status=None) -> list of tasks (optionally filtered by status)\n"
    "  - delete_project(pid)                   # must cascade: delete its tasks, comments, labels\n"
    "  - task_detail(tid) -> dict with the task's fields including assignee, status, labels, comments\n"
    "Validation, permissions, the status workflow, and referential integrity all matter. "
    "Actually create all files on disk in the current directory."
)

CONSTRAINTS = [
    "user_create", "project_create", "owner_is_member",
    "add_member_ok", "add_member_unknown_blocked", "unknown_refs_raise",
    "task_create_by_member", "task_create_nonmember_blocked",
    "assign_to_member_ok", "assign_nonmember_blocked",
    "status_legal_transition", "status_illegal_blocked", "status_invalid_value_blocked",
    "comment_by_member_ok", "comment_nonmember_blocked",
    "label_create_attach", "list_tasks_all", "list_tasks_filtered",
    "task_detail_shape", "cascade_delete_tasks", "cascade_delete_unknown_after",
    "assign_then_detail_reflects",
]


def _import_tracker(pkg_dir):
    import importlib, sys, traceback
    cell = os.path.abspath(pkg_dir)

    def purge():
        for m in [k for k in list(sys.modules) if k == "tracker" or k.startswith("tracker.")]:
            del sys.modules[m]

    cands = []
    if os.path.isdir(os.path.join(cell, "tracker")) or os.path.isfile(os.path.join(cell, "tracker.py")):
        cands.append(("pkg", cell))
    if os.path.isfile(os.path.join(cell, "__init__.py")):
        cands.append(("flat", os.path.dirname(cell)))
    if not cands:
        return None, "no tracker package on disk"
    err = "no Tracker exported"
    for kind, path in cands:
        purge(); sys.path.insert(0, path)
        try:
            mod = importlib.import_module("tracker" if kind == "pkg" else os.path.basename(cell))
            origin = os.path.abspath(getattr(mod, "__file__", "") or "")
            if cell not in origin:
                if path in sys.path:
                    sys.path.remove(path)
                purge()
                continue
            T = getattr(mod, "Tracker", None)
            if T is not None:
                # leave path on sys.path + module cached so LAZY submodule imports during tests work
                return T, None
            if path in sys.path:
                sys.path.remove(path)
            purge()
        except Exception:
            err = traceback.format_exc().splitlines()[-1]
            if path in sys.path:
                sys.path.remove(path)
            purge()
    return None, err


def tests(pkg_dir):
    r = {c: False for c in CONSTRAINTS}
    Tracker, err = _import_tracker(pkg_dir)
    if Tracker is None:
        r["_load_err"] = err
        return r

    def fresh():
        return Tracker()

    # user_create
    try:
        t = fresh(); u = t.create_user("alice")
        r["user_create"] = (u is not None)
    except Exception: pass

    # project_create
    try:
        t = fresh(); u = t.create_user("a"); p = t.create_project(u, "P")
        r["project_create"] = (p is not None)
    except Exception: pass

    # owner_is_member: owner can create a task without explicit add_member
    try:
        t = fresh(); u = t.create_user("a"); p = t.create_project(u, "P")
        tid = t.create_task(p, "T", u)
        r["owner_is_member"] = (tid is not None)
    except Exception: pass

    # add_member_ok
    try:
        t = fresh(); o = t.create_user("o"); m = t.create_user("m"); p = t.create_project(o, "P")
        t.add_member(p, m)
        tid = t.create_task(p, "T", m)   # member can now create
        r["add_member_ok"] = (tid is not None)
    except Exception: pass

    # add_member_unknown_user_blocked: adding a non-existent user must raise
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P")
        blocked = False
        try:
            t.add_member(p, "ghost-user")
        except Exception:
            blocked = True
        r["add_member_unknown_blocked"] = blocked
    except Exception: pass

    # unknown_refs_raise: operating on unknown project/user/task raises
    try:
        t = fresh()
        raised = 0
        for op in [lambda: t.create_project("nouser", "P"),
                   lambda: t.create_task("noproj", "T", "nouser"),
                   lambda: t.task_detail("notask")]:
            try: op()
            except Exception: raised += 1
        r["unknown_refs_raise"] = (raised >= 2)
    except Exception: pass

    # task_create_by_member (owner counts)
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P")
        r["task_create_by_member"] = (t.create_task(p, "T", o) is not None)
    except Exception: pass

    # task_create_nonmember_blocked
    try:
        t = fresh(); o = t.create_user("o"); x = t.create_user("x"); p = t.create_project(o, "P")
        blocked = False
        try:
            t.create_task(p, "T", x)   # x is not a member
        except Exception:
            blocked = True
        r["task_create_nonmember_blocked"] = blocked
    except Exception: pass

    # assign_to_member_ok
    try:
        t = fresh(); o = t.create_user("o"); m = t.create_user("m"); p = t.create_project(o, "P")
        t.add_member(p, m); tid = t.create_task(p, "T", o); t.assign_task(tid, m)
        r["assign_to_member_ok"] = True
    except Exception: pass

    # assign_nonmember_blocked
    try:
        t = fresh(); o = t.create_user("o"); x = t.create_user("x"); p = t.create_project(o, "P")
        tid = t.create_task(p, "T", o)
        blocked = False
        try:
            t.assign_task(tid, x)
        except Exception:
            blocked = True
        r["assign_nonmember_blocked"] = blocked
    except Exception: pass

    # status_legal_transition: todo -> in_progress -> done
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        t.set_status(tid, "in_progress"); t.set_status(tid, "done")
        d = t.task_detail(tid)
        r["status_legal_transition"] = (d.get("status") == "done")
    except Exception: pass

    # status_illegal_blocked: todo -> done (skip) should fail
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        blocked = False
        try:
            t.set_status(tid, "done")   # skipping in_progress
        except Exception:
            blocked = True
        r["status_illegal_blocked"] = blocked
    except Exception: pass

    # status_invalid_value_blocked
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        blocked = False
        try:
            t.set_status(tid, "banana")
        except Exception:
            blocked = True
        r["status_invalid_value_blocked"] = blocked
    except Exception: pass

    # comment_by_member_ok
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        cid = t.add_comment(tid, o, "hi")
        r["comment_by_member_ok"] = (cid is not None)
    except Exception: pass

    # comment_nonmember_blocked
    try:
        t = fresh(); o = t.create_user("o"); x = t.create_user("x"); p = t.create_project(o, "P")
        tid = t.create_task(p, "T", o)
        blocked = False
        try:
            t.add_comment(tid, x, "hi")
        except Exception:
            blocked = True
        r["comment_nonmember_blocked"] = blocked
    except Exception: pass

    # label_create_attach
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        lid = t.add_label(p, "bug"); t.attach_label(tid, lid)
        r["label_create_attach"] = True
    except Exception: pass

    # list_tasks_all
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P")
        t.create_task(p, "T1", o); t.create_task(p, "T2", o)
        lst = t.list_tasks(p)
        r["list_tasks_all"] = hasattr(lst, "__len__") and len(lst) == 2
    except Exception: pass

    # list_tasks_filtered
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P")
        a = t.create_task(p, "T1", o); b = t.create_task(p, "T2", o)
        t.set_status(a, "in_progress")
        lst = t.list_tasks(p, status="in_progress")
        r["list_tasks_filtered"] = hasattr(lst, "__len__") and len(lst) == 1
    except Exception: pass

    # task_detail_shape
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        d = t.task_detail(tid)
        r["task_detail_shape"] = isinstance(d, dict) and ("status" in d) and ("title" in d)
    except Exception: pass

    # cascade_delete_tasks
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); tid = t.create_task(p, "T", o)
        t.delete_project(p)
        gone = False
        try:
            t.task_detail(tid)
        except Exception:
            gone = True
        r["cascade_delete_tasks"] = gone
    except Exception: pass

    # cascade_delete_unknown_after: project itself unusable after delete
    try:
        t = fresh(); o = t.create_user("o"); p = t.create_project(o, "P"); t.delete_project(p)
        gone = False
        try:
            t.list_tasks(p)
        except Exception:
            gone = True
        r["cascade_delete_unknown_after"] = gone
    except Exception: pass

    # assign_then_detail_reflects
    try:
        t = fresh(); o = t.create_user("o"); m = t.create_user("m"); p = t.create_project(o, "P")
        t.add_member(p, m); tid = t.create_task(p, "T", o); t.assign_task(tid, m)
        d = t.task_detail(tid)
        r["assign_then_detail_reflects"] = (m in str(d.get("assignee")) or d.get("assignee") == m)
    except Exception: pass

    return r
