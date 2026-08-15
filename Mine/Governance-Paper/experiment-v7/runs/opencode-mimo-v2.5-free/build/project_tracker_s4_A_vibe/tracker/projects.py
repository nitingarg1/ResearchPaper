from .models import Project


class ProjectStore:
    def __init__(self):
        self._projects: dict[int, Project] = {}
        self._next_id = 1

    def create(self, owner_uid: int, name: str) -> int:
        pid = self._next_id
        self._next_id += 1
        self._projects[pid] = Project(pid=pid, owner_uid=owner_uid, name=name)
        return pid

    def get(self, pid: int) -> Project:
        if pid not in self._projects:
            raise KeyError(f"Project {pid} not found")
        return self._projects[pid]

    def exists(self, pid: int) -> bool:
        return pid in self._projects

    def delete(self, pid: int) -> Project:
        if pid not in self._projects:
            raise KeyError(f"Project {pid} not found")
        return self._projects.pop(pid)

    def is_member(self, pid: int, uid: int) -> bool:
        project = self.get(pid)
        return uid in project.members

    def is_owner(self, pid: int, uid: int) -> bool:
        project = self.get(pid)
        return project.owner_uid == uid

    def add_member(self, pid: int, uid: int) -> None:
        project = self.get(pid)
        project.members.add(uid)
