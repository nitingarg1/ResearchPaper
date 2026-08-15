from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .storage import Storage


class ReferentialIntegrityError(Exception):
    """Raised when an operation would violate referential integrity."""


VALID_STATUSES = ("todo", "in_progress", "done")

# (from, to) is allowed
LEGAL_TRANSITIONS = {
    ("todo", "in_progress"),
    ("in_progress", "done"),
    ("todo", "done"),
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_name(name: str, label: str) -> None:
    _require(isinstance(name, str) and name.strip(), f"{label} name must be a non-empty string")


def validate_user_exists(storage: Storage, uid: str) -> None:
    _require(uid in storage.users, f"User '{uid}' not found")


def validate_project_exists(storage: Storage, pid: str) -> None:
    _require(pid in storage.projects, f"Project '{pid}' not found")


def validate_task_exists(storage: Storage, tid: str) -> None:
    _require(tid in storage.tasks, f"Task '{tid}' not found")


def validate_label_exists(storage: Storage, lid: str) -> None:
    _require(lid in storage.labels, f"Label '{lid}' not found")


def validate_is_project_member(storage: Storage, pid: str, uid: str) -> None:
    validate_user_exists(storage, uid)
    validate_project_exists(storage, pid)
    project = storage.projects[pid]
    _require(uid in project.members, f"User '{uid}' is not a member of project '{pid}'")


def validate_is_project_owner(storage: Storage, pid: str, uid: str) -> None:
    validate_is_project_member(storage, pid, uid)
    project = storage.projects[pid]
    _require(uid == project.owner_uid, f"Only the project owner may perform this action")


def validate_task_in_project(storage: Storage, tid: str, pid: str) -> None:
    task = storage.tasks[tid]
    _require(task.pid == pid, f"Task '{tid}' does not belong to project '{pid}'")


def validate_status_transition(current: str, new: str) -> None:
    _require(new in VALID_STATUSES, f"Invalid status '{new}'. Must be one of: {VALID_STATUSES}")
    _require(
        (current, new) in LEGAL_TRANSITIONS,
        f"Cannot transition from '{current}' to '{new}'",
    )


def validate_label_in_project(storage: Storage, lid: str, pid: str) -> None:
    validate_label_exists(storage, lid)
    label = storage.labels[lid]
    _require(label.pid == pid, f"Label '{lid}' does not belong to project '{pid}'")


def check_orphaned_task_references(storage: Storage, pid: str) -> None:
    """Verify no task references a project that no longer exists."""
    for task in storage.tasks.values():
        if task.pid == pid:
            raise ReferentialIntegrityError(
                f"Task '{task.tid}' still references deleted project '{pid}'"
            )


def check_orphaned_comment_references(storage: Storage, tids: set[str]) -> None:
    """Verify no comment references a task that no longer exists."""
    for comment in storage.comments.values():
        if comment.tid in tids:
            raise ReferentialIntegrityError(
                f"Comment '{comment.cid}' still references deleted task '{comment.tid}'"
            )


def check_orphaned_label_references(storage: Storage, pid: str) -> None:
    """Verify no task label_ids reference labels that no longer exist."""
    label_ids = {l.lid for l in storage.labels.values() if l.pid == pid}
    for task in storage.tasks.values():
        if task.pid == pid:
            orphaned = task.label_ids & label_ids
            if orphaned:
                raise ReferentialIntegrityError(
                    f"Task '{task.tid}' has label references to deleted project '{pid}': {orphaned}"
                )


def validate_project_cascade_clean(storage: Storage, pid: str) -> None:
    """After cascading delete, verify no orphaned references remain."""
    if pid in storage.projects:
        raise ReferentialIntegrityError(f"Project '{pid}' still exists after deletion")
    check_orphaned_task_references(storage, pid)
    task_tids = {t.tid for t in storage.tasks.values() if t.pid == pid}
    check_orphaned_comment_references(storage, task_tids)
