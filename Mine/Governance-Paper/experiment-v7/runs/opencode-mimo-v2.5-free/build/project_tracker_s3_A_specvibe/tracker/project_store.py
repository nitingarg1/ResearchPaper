from __future__ import annotations

from .models import Project
from .validation import validate_id, validate_string


class ProjectStore:
    def __init__(self) -> None:
        self._projects: dict[int, Project] = {}
        self._next_id: int = 1

    def create(self, owner_uid: int, name: str) -> int:
        validate_string(name, "name")
        pid = self._next_id
        self._next_id += 1
        self._projects[pid] = Project(
            id=pid, name=name, owner_uid=owner_uid, members={owner_uid}
        )
        return pid

    def get(self, pid: int) -> Project:
        validate_id(pid, "pid")
        if pid not in self._projects:
            raise LookupError(f"Project {pid} does not exist")
        return self._projects[pid]

    def exists(self, pid: int) -> bool:
        return pid in self._projects

    def delete(self, pid: int) -> None:
        validate_id(pid, "pid")
        if pid not in self._projects:
            raise LookupError(f"Project {pid} does not exist")
        del self._projects[pid]
