from tracker.models.project import Project
from tracker.storage.base import BaseStorage


class ProjectStorage(BaseStorage[Project]):
    def create(self, owner_uid: int, name: str, created_at: float) -> Project:
        pid = self._next_id()
        project = Project(
            pid=pid,
            owner_uid=owner_uid,
            name=name,
            members={owner_uid},
            created_at=created_at,
        )
        self.add(project, pid)
        return project
