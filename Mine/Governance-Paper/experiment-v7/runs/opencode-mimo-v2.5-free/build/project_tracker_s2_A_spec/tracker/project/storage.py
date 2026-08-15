from typing import Dict

from tracker.project.model import Project


class ProjectStorage:
    def __init__(self) -> None:
        self._projects: Dict[int, Project] = {}
        self._next_id: int = 1

    def add(self, owner_id: int, name: str) -> int:
        project = Project(id=self._next_id, owner_id=owner_id, name=name, members={owner_id})
        self._projects[project.id] = project
        self._next_id += 1
        return project.id

    def get(self, pid: int) -> Project:
        project = self._projects.get(pid)
        if project is None:
            raise LookupError(f"Project {pid} not found")
        return project

    def exists(self, pid: int) -> bool:
        return pid in self._projects

    def delete(self, pid: int) -> None:
        if pid not in self._projects:
            raise LookupError(f"Project {pid} not found")
        del self._projects[pid]
