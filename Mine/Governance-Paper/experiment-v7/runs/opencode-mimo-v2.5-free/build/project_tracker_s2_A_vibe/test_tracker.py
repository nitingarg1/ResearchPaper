"""Quick smoke tests for the tracker package."""
import sys
sys.path.insert(0, ".")

from tracker import Tracker


def test_create_user():
    t = Tracker()
    uid = t.create_user("Alice")
    assert uid.startswith("u"), f"Expected uid prefix 'u', got {uid}"
    print("  create_user OK")


def test_create_project():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "My Project")
    assert pid.startswith("p"), f"Expected pid prefix 'p', got {pid}"
    print("  create_project OK")


def test_create_task():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "My Project")
    tid = t.create_task(pid, "Write docs", uid)
    assert tid.startswith("t"), f"Expected tid prefix 't', got {tid}"
    detail = t.task_detail(tid)
    assert detail["title"] == "Write docs"
    assert detail["status"] == "todo"
    assert detail["creator_uid"] == uid
    assert detail["assignee_uid"] is None
    print("  create_task OK")


def test_task_detail():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "My Project")
    lid = t.add_label(pid, "urgent")
    tid = t.create_task(pid, "Fix bug", uid)
    t.attach_label(tid, lid)
    cid = t.add_comment(tid, uid, "Looks critical")
    detail = t.task_detail(tid)
    assert len(detail["labels"]) == 1
    assert detail["labels"][0]["name"] == "urgent"
    assert len(detail["comments"]) == 1
    assert detail["comments"][0]["text"] == "Looks critical"
    print("  task_detail OK")


def test_assign_task():
    t = Tracker()
    a = t.create_user("Alice")
    b = t.create_user("Bob")
    pid = t.create_project(a, "P")
    t.add_member(pid, b, a)
    tid = t.create_task(pid, "T", a)
    t.assign_task(tid, b)
    detail = t.task_detail(tid)
    assert detail["assignee_uid"] == b
    assert detail["assignee_name"] == "Bob"
    print("  assign_task OK")


def test_set_status():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "P")
    tid = t.create_task(pid, "T", uid)
    t.set_status(tid, "in_progress")
    assert t.task_detail(tid)["status"] == "in_progress"
    t.set_status(tid, "done")
    assert t.task_detail(tid)["status"] == "done"
    print("  set_status OK")


def test_list_tasks():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "P")
    t1 = t.create_task(pid, "A", uid)
    t2 = t.create_task(pid, "B", uid)
    t.set_status(t1, "in_progress")
    all_tasks = t.list_tasks(pid)
    assert len(all_tasks) == 2
    in_progress = t.list_tasks(pid, status="in_progress")
    assert len(in_progress) == 1
    assert in_progress[0]["tid"] == t1
    print("  list_tasks OK")


def test_delete_project():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "P")
    lid = t.add_label(pid, "X")
    tid = t.create_task(pid, "T", uid)
    t.add_comment(tid, uid, "hi")
    t.delete_project(pid)
    # Project itself is gone
    try:
        t.list_tasks(pid)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Tasks are gone
    try:
        t.task_detail(tid)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Labels are gone (label lookup via attach would fail)
    try:
        t.attach_label(tid, lid)
        assert False, "Should have raised"
    except ValueError:
        pass
    print("  delete_project OK")


def test_delete_project_referential_integrity():
    from tracker import ReferentialIntegrityError
    t = Tracker()
    alice = t.create_user("Alice")
    bob = t.create_user("Bob")
    pid = t.create_project(alice, "Project X")
    t.add_member(pid, bob, alice)
    lid_a = t.add_label(pid, "bug")
    lid_b = t.add_label(pid, "feature")
    tid1 = t.create_task(pid, "Task 1", alice)
    tid2 = t.create_task(pid, "Task 2", bob)
    t.attach_label(tid1, lid_a)
    t.attach_label(tid2, lid_b)
    c1 = t.add_comment(tid1, alice, "first comment")
    c2 = t.add_comment(tid2, bob, "second comment")
    t.assign_task(tid2, alice)
    t.set_status(tid1, "in_progress")
    # Delete — should cascade cleanly, no ReferentialIntegrityError raised
    t.delete_project(pid)
    # All artifacts are gone
    try:
        t.task_detail(tid1)
        assert False, "task_detail(tid1) should raise"
    except ValueError:
        pass
    try:
        t.task_detail(tid2)
        assert False, "task_detail(tid2) should raise"
    except ValueError:
        pass
    try:
        t.list_tasks(pid)
        assert False, "list_tasks(pid) should raise"
    except ValueError:
        pass
    # A second delete should fail (project no longer exists)
    try:
        t.delete_project(pid)
        assert False, "Double-delete should raise"
    except ValueError:
        pass
    print("  delete_project_referential_integrity OK")


def test_delete_project_no_tasks_or_labels():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "Empty")
    t.delete_project(pid)
    try:
        t.list_tasks(pid)
        assert False, "Should have raised"
    except ValueError:
        pass
    print("  delete_project_no_tasks_or_labels OK")


def test_delete_project_other_projects_unaffected():
    t = Tracker()
    uid = t.create_user("Alice")
    pid1 = t.create_project(uid, "P1")
    pid2 = t.create_project(uid, "P2")
    tid1 = t.create_task(pid1, "T1", uid)
    tid2 = t.create_task(pid2, "T2", uid)
    lid1 = t.add_label(pid1, "L1")
    lid2 = t.add_label(pid2, "L2")
    c1 = t.add_comment(tid1, uid, "c1")
    c2 = t.add_comment(tid2, uid, "c2")
    # Delete P1 — P2 and its artifacts must remain untouched
    t.delete_project(pid1)
    detail = t.task_detail(tid2)
    assert detail["title"] == "T2"
    assert detail["pid"] == pid2
    assert len(t.list_tasks(pid2)) == 1
    print("  delete_project_other_projects_unaffected OK")


def test_permissions():
    t = Tracker()
    a = t.create_user("Alice")
    b = t.create_user("Bob")
    c = t.create_user("Charlie")
    pid = t.create_project(a, "P")
    # Bob is not a member, cannot create tasks
    try:
        t.create_task(pid, "T", b)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Alice (owner) adds Bob
    t.add_member(pid, b, a)
    # Bob can now create tasks
    t.create_task(pid, "T", b)
    # Non-owner cannot add members
    try:
        t.add_member(pid, c, b)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Cannot add a user who is already a member
    try:
        t.add_member(pid, b, a)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Cannot add a non-existent user
    try:
        t.add_member(pid, "fake", a)
        assert False, "Should have raised"
    except ValueError:
        pass
    print("  permissions OK")


def test_remove_member():
    t = Tracker()
    a = t.create_user("Alice")
    b = t.create_user("Bob")
    c = t.create_user("Charlie")
    pid = t.create_project(a, "P")
    t.add_member(pid, b, a)
    # Non-owner cannot remove members
    try:
        t.remove_member(pid, b, b)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Owner removes Bob
    t.remove_member(pid, b, a)
    # Bob is no longer a member, cannot create tasks
    try:
        t.create_task(pid, "T", b)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Cannot remove a non-member
    try:
        t.remove_member(pid, b, a)
        assert False, "Should have raised"
    except ValueError:
        pass
    # Cannot remove the owner
    try:
        t.remove_member(pid, a, a)
        assert False, "Should have raised"
    except ValueError:
        pass
    print("  remove_member OK")


def test_status_workflow():
    t = Tracker()
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "P")
    tid = t.create_task(pid, "T", uid)
    # done -> todo is illegal
    t.set_status(tid, "done")
    try:
        t.set_status(tid, "todo")
        assert False, "Should have raised"
    except ValueError:
        pass
    # done -> in_progress is illegal
    try:
        t.set_status(tid, "in_progress")
        assert False, "Should have raised"
    except ValueError:
        pass
    print("  status_workflow OK")


if __name__ == "__main__":
    tests = [
        test_create_user,
        test_create_project,
        test_create_task,
        test_task_detail,
        test_assign_task,
        test_set_status,
        test_list_tasks,
        test_delete_project,
        test_delete_project_referential_integrity,
        test_delete_project_no_tasks_or_labels,
        test_delete_project_other_projects_unaffected,
        test_permissions,
        test_remove_member,
        test_status_workflow,
    ]
    for fn in tests:
        print(f"Running {fn.__name__}...")
        fn()
    print("\nAll tests passed!")
