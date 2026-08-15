from typing import Dict
from tracker.models.project import Project


class ProjectStorage:
    def __init__(self):
        self._projects: Dict[str, Project] = {}
        self._next_id = 1

    def add(self, name: str, owner_uid: str) -> str:
        pid = str(self._next_id)
        self._next_id += 1
        self._projects[pid] = Project(pid=pid, name=name, owner_uid=owner_uid)
        return pid

    def get(self, pid: str) -> Project:
        project = self._projects.get(pid)
        if not project:
            raise KeyError(f"Project '{pid}' not found")
        return project

    def exists(self, pid: str) -> bool:
        return pid in self._projects

    def remove(self, pid: str):
        if pid not in self._projects:
            raise KeyError(f"Project '{pid}' not found")
        del self._projects[pid]
