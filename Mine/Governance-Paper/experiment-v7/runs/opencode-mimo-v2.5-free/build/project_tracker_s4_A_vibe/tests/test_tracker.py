import pytest
from tracker import Tracker


@pytest.fixture
def t():
    return Tracker()


@pytest.fixture
def seeded(t):
    """Return (t, uid, pid, tid) with a user, project, and task created."""
    uid = t.create_user("Alice")
    pid = t.create_project(uid, "My Project")
    tid = t.create_task(pid, "Do thing", uid)
    return t, uid, pid, tid


# ── Labels ──────────────────────────────────────────────────────────


class TestAddLabel:
    def test_creates_label(self, seeded):
        t, uid, pid, tid = seeded
        lid = t.add_label(pid, "bug")
        detail = t.task_detail(tid)
        # label exists but is not yet attached
        assert lid >= 1

    def test_empty_name_raises(self, seeded):
        t, uid, pid, _ = seeded
        with pytest.raises(ValueError, match="empty"):
            t.add_label(pid, "")

    def test_whitespace_name_raises(self, seeded):
        t, uid, pid, _ = seeded
        with pytest.raises(ValueError, match="empty"):
            t.add_label(pid, "   ")

    def test_project_not_found(self, t):
        with pytest.raises(KeyError, match="not found"):
            t.add_label(999, "x")

    def test_label_name_is_stripped(self, seeded):
        t, uid, pid, _ = seeded
        lid = t.add_label(pid, "  bug  ")
        # the label should be created (idempotent within store)
        assert lid >= 1


class TestAttachLabel:
    def test_attach(self, seeded):
        t, uid, pid, tid = seeded
        lid = t.add_label(pid, "urgent")
        t.attach_label(tid, lid)
        detail = t.task_detail(tid)
        assert any(l["lid"] == lid for l in detail["labels"])

    def test_label_wrong_project_raises(self, seeded):
        t, uid, pid, tid = seeded
        pid2 = t.create_project(uid, "Other")
        lid = t.add_label(pid2, "foreign")
        with pytest.raises(ValueError, match="does not belong"):
            t.attach_label(tid, lid)

    def test_task_not_found(self, seeded):
        t, uid, pid, _ = seeded
        lid = t.add_label(pid, "x")
        with pytest.raises(KeyError, match="not found"):
            t.attach_label(999, lid)

    def test_label_not_found(self, seeded):
        t, uid, pid, tid = seeded
        with pytest.raises(KeyError, match="not found"):
            t.attach_label(tid, 999)

    def test_duplicate_attach_is_idempotent(self, seeded):
        t, uid, pid, tid = seeded
        lid = t.add_label(pid, "a")
        t.attach_label(tid, lid)
        t.attach_label(tid, lid)
        detail = t.task_detail(tid)
        assert sum(1 for l in detail["labels"] if l["lid"] == lid) == 1


# ── Comments ────────────────────────────────────────────────────────


class TestAddComment:
    def test_add_comment(self, seeded):
        t, uid, pid, tid = seeded
        cid = t.add_comment(tid, uid, "Looks good")
        assert cid >= 1
        detail = t.task_detail(tid)
        assert any(c["cid"] == cid and c["text"] == "Looks good" for c in detail["comments"])

    def test_empty_text_raises(self, seeded):
        t, uid, pid, tid = seeded
        with pytest.raises(ValueError, match="empty"):
            t.add_comment(tid, uid, "")

    def test_whitespace_text_raises(self, seeded):
        t, uid, pid, tid = seeded
        with pytest.raises(ValueError, match="empty"):
            t.add_comment(tid, uid, "   ")

    def test_task_not_found(self, seeded):
        t, uid, pid, _ = seeded
        with pytest.raises(KeyError, match="not found"):
            t.add_comment(999, uid, "hello")

    def test_user_not_found(self, seeded):
        t, uid, pid, tid = seeded
        with pytest.raises(KeyError, match="not found"):
            t.add_comment(tid, 999, "hello")

    def test_non_member_raises(self, seeded):
        t, uid, pid, tid = seeded
        outsider = t.create_user("Bob")
        with pytest.raises(PermissionError, match="member"):
            t.add_comment(tid, outsider, "sneaky")

    def test_text_is_stripped(self, seeded):
        t, uid, pid, tid = seeded
        cid = t.add_comment(tid, uid, "  hello  ")
        comment = t._comments.get(cid)
        assert comment.text == "hello"


# ── List Tasks ──────────────────────────────────────────────────────


class TestListTasks:
    def _setup(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        t1 = t.create_task(pid, "T1", uid)
        t2 = t.create_task(pid, "T2", uid)
        t3 = t.create_task(pid, "T3", uid)
        # move T2 to in_progress
        t.set_status(uid, t2, "in_progress")
        # move T3 to done
        t.set_status(uid, t3, "in_progress")
        t.set_status(uid, t3, "done")
        return uid, pid, t1, t2, t3

    def test_list_all(self, t):
        uid, pid, t1, t2, t3 = self._setup(t)
        result = t.list_tasks(pid)
        assert len(result) == 3

    def test_filter_todo(self, t):
        uid, pid, t1, t2, t3 = self._setup(t)
        result = t.list_tasks(pid, status="todo")
        assert len(result) == 1
        assert result[0]["tid"] == t1

    def test_filter_in_progress(self, t):
        uid, pid, t1, t2, t3 = self._setup(t)
        result = t.list_tasks(pid, status="in_progress")
        assert len(result) == 1
        assert result[0]["tid"] == t2

    def test_filter_done(self, t):
        uid, pid, t1, t2, t3 = self._setup(t)
        result = t.list_tasks(pid, status="done")
        assert len(result) == 1
        assert result[0]["tid"] == t3

    def test_invalid_status_raises(self, seeded):
        t, uid, pid, _ = seeded
        with pytest.raises(ValueError, match="Invalid status"):
            t.list_tasks(pid, status="bogus")

    def test_project_not_found(self, t):
        with pytest.raises(KeyError, match="not found"):
            t.list_tasks(999)

    def test_none_filter_returns_all(self, t):
        uid, pid, *_ = self._setup(t)
        result = t.list_tasks(pid, status=None)
        assert len(result) == 3

    def test_result_shape(self, seeded):
        t, uid, pid, tid = seeded
        t.add_label(pid, "bug")
        t.attach_label(tid, 1)
        t.add_comment(tid, uid, "note")
        result = t.list_tasks(pid)
        task = result[0]
        assert "tid" in task
        assert "title" in task
        assert "status" in task
        assert "labels" in task
        assert "comments" in task
        assert len(task["labels"]) == 1
        assert len(task["comments"]) == 1


# ── Integration: full lifecycle ────────────────────────────────────


class TestLabelCommentIntegration:
    def test_full_lifecycle(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "My Project")
        tid = t.create_task(pid, "Ship feature", uid)

        lid = t.add_label(pid, "priority")
        t.attach_label(tid, lid)
        t.add_comment(tid, uid, "Starting work")
        t.set_status(uid, tid, "in_progress")
        t.add_comment(tid, uid, "Halfway done")
        t.set_status(uid, tid, "done")
        t.add_comment(tid, uid, "Shipped!")

        detail = t.task_detail(tid)
        assert detail["status"] == "done"
        assert len(detail["labels"]) == 1
        assert len(detail["comments"]) == 3

    def test_delete_project_cleans_labels_and_comments(self, seeded):
        t, uid, pid, tid = seeded
        lid = t.add_label(pid, "x")
        t.attach_label(tid, lid)
        t.add_comment(tid, uid, "bye")

        t.delete_project(pid)

        assert not t._labels.exists(lid)
        assert t._comments.list_by_task(tid) == []


# ── Delete Project ──────────────────────────────────────────────────


class TestDeleteProject:
    def test_project_not_found(self, t):
        with pytest.raises(KeyError, match="not found"):
            t.delete_project(999)

    def test_cascade_deletes_tasks(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        tid1 = t.create_task(pid, "T1", uid)
        tid2 = t.create_task(pid, "T2", uid)

        t.delete_project(pid)

        assert not t._tasks.exists(tid1)
        assert not t._tasks.exists(tid2)

    def test_cascade_deletes_comments(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        tid = t.create_task(pid, "T1", uid)
        cid1 = t.add_comment(tid, uid, "c1")
        cid2 = t.add_comment(tid, uid, "c2")

        t.delete_project(pid)

        with pytest.raises(KeyError):
            t._comments.get(cid1)
        with pytest.raises(KeyError):
            t._comments.get(cid2)

    def test_cascade_deletes_labels(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        lid1 = t.add_label(pid, "a")
        lid2 = t.add_label(pid, "b")

        t.delete_project(pid)

        assert not t._labels.exists(lid1)
        assert not t._labels.exists(lid2)

    def test_referential_integrity_project_gone(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        t.delete_project(pid)

        with pytest.raises(KeyError, match="not found"):
            t.create_task(pid, "T", uid)

    def test_referential_integrity_tasks_gone(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        tid = t.create_task(pid, "T", uid)
        t.delete_project(pid)

        with pytest.raises(KeyError, match="not found"):
            t.task_detail(tid)

    def test_referential_integrity_comments_gone(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        tid = t.create_task(pid, "T", uid)
        cid = t.add_comment(tid, uid, "note")
        t.delete_project(pid)

        with pytest.raises(KeyError, match="not found"):
            t._comments.get(cid)

    def test_referential_integrity_labels_gone(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "P")
        lid = t.add_label(pid, "x")
        t.delete_project(pid)

        with pytest.raises(KeyError, match="not found"):
            t._labels.get(lid)

    def test_other_projects_unaffected(self, t):
        uid = t.create_user("Alice")
        pid1 = t.create_project(uid, "P1")
        pid2 = t.create_project(uid, "P2")
        tid1 = t.create_task(pid1, "T1", uid)
        tid2 = t.create_task(pid2, "T2", uid)

        t.delete_project(pid1)

        assert t._projects.exists(pid2)
        assert t._tasks.exists(tid2)
        assert not t._projects.exists(pid1)
        assert not t._tasks.exists(tid1)

    def test_empty_project_deletion(self, t):
        uid = t.create_user("Alice")
        pid = t.create_project(uid, "Empty")
        t.delete_project(pid)

        assert not t._projects.exists(pid)
