from typing import Optional

from tracker.models.label import Label
from tracker.storage.base import BaseStorage


class LabelStorage(BaseStorage[Label]):
    def create(self, pid: int, name: str) -> Label:
        lid = self._next_id()
        label = Label(lid=lid, pid=pid, name=name)
        self.add(label, lid)
        return label

    def find_by_project_and_name(self, pid: int, name: str) -> Optional[Label]:
        for label in self._data.values():
            if label.pid == pid and label.name == name:
                return label
        return None

    def remove_by_project(self, pid: int) -> None:
        to_remove = [l.lid for l in self._data.values() if l.pid == pid]
        for lid in to_remove:
            self.remove(lid)
