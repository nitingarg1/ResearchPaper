from typing import Dict, List
from tracker.models.label import Label


class LabelStorage:
    def __init__(self):
        self._labels: Dict[str, Label] = {}
        self._next_id = 1

    def add(self, pid: str, name: str) -> str:
        lid = str(self._next_id)
        self._next_id += 1
        self._labels[lid] = Label(lid=lid, pid=pid, name=name)
        return lid

    def get(self, lid: str) -> Label:
        label = self._labels.get(lid)
        if not label:
            raise KeyError(f"Label '{lid}' not found")
        return label

    def exists(self, lid: str) -> bool:
        return lid in self._labels

    def list_by_project(self, pid: str) -> List[Label]:
        return [l for l in self._labels.values() if l.pid == pid]

    def remove_by_project(self, pid: str) -> List[str]:
        removed = [lid for lid, l in self._labels.items() if l.pid == pid]
        for lid in removed:
            del self._labels[lid]
        return removed

    def remove(self, lid: str):
        if lid not in self._labels:
            raise KeyError(f"Label '{lid}' not found")
        del self._labels[lid]
