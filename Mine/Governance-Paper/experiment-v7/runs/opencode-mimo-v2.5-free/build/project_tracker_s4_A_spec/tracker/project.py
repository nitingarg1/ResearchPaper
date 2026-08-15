from __future__ import annotations

from tracker.models import Project
from tracker.validation import validate_non_empty_string


class ProjectStore:
    def __init__(self) -> None:
        self._projects: dict[int, Project] = {}
        self._next_id: int = 1

    def create(self, owner_uid: int, name: str) -> int:
        validate_non_empty_string(name, "name")
        pid = self._next_id
        self._next_id += 1
        project = Project(id=pid, owner_uid=owner_uid, name=name, members={owner_uid})
        self._projects[pid] = project
        return pid

    def get(self, pid: int) -> Project:
        if pid not in self._projects:
            raise ValueError(f"Project {pid} does not exist")
        return self._projects[pid]

    def exists(self, pid: int) -> bool:
        return pid in self._projects

    def add_member(self, pid: int, uid: int) -> None:
        project = self.get(pid)
        project.members.add(uid)

    def is_member(self, pid: int, uid: int) -> bool:
        project = self.get(pid)
        return uid in project.members

    def is_owner(self, pid: int, uid: int) -> bool:
        project = self.get(pid)
        return project.owner_uid == uid

    def delete(self, pid: int) -> None:
        self.get(pid)  # raises if not found
        del self._projects[pid]
