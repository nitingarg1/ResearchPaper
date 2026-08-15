from __future__ import annotations

from .storage import Storage


def validate_string(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a str, got {type(value).__name__}")
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must not be empty or whitespace-only")
    return stripped


def validate_uid(uid: object, storage: Storage) -> None:
    if not isinstance(uid, int):
        raise TypeError(f"uid must be an int, got {type(uid).__name__}")
    if uid not in storage._users:
        raise LookupError(f"User {uid} not found")


def validate_pid(pid: object, storage: Storage) -> None:
    if not isinstance(pid, int):
        raise TypeError(f"pid must be an int, got {type(pid).__name__}")
    if pid not in storage._projects:
        raise LookupError(f"Project {pid} not found")


def validate_tid(tid: object, storage: Storage) -> None:
    if not isinstance(tid, int):
        raise TypeError(f"tid must be an int, got {type(tid).__name__}")
    if tid not in storage._tasks:
        raise LookupError(f"Task {tid} not found")


def validate_lid(lid: object, storage: Storage) -> None:
    if not isinstance(lid, int):
        raise TypeError(f"lid must be an int, got {type(lid).__name__}")
    if lid not in storage._labels:
        raise LookupError(f"Label {lid} not found")


def validate_status(status: object) -> str:
    valid = {"todo", "in_progress", "done"}
    if status not in valid:
        raise ValueError(f"Invalid status '{status}'; must be one of {sorted(valid)}")
    return status


def is_member(pid: int, uid: int, storage: Storage) -> bool:
    return uid in storage._projects[pid].members
