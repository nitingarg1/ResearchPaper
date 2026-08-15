from __future__ import annotations

from tracker.models import Label
from tracker.validation import validate_non_empty_string


class LabelStore:
    def __init__(self) -> None:
        self._labels: dict[int, Label] = {}
        self._next_id: int = 1

    def create(self, pid: int, name: str) -> int:
        validate_non_empty_string(name, "name")
        # Check uniqueness within project
        for label in self._labels.values():
            if label.pid == pid and label.name == name:
                raise ValueError(
                    f"Label '{name}' already exists in project {pid}"
                )
        lid = self._next_id
        self._next_id += 1
        label = Label(id=lid, pid=pid, name=name)
        self._labels[lid] = label
        return lid

    def get(self, lid: int) -> Label:
        if lid not in self._labels:
            raise ValueError(f"Label {lid} does not exist")
        return self._labels[lid]

    def exists(self, lid: int) -> bool:
        return lid in self._labels

    def delete_by_project(self, pid: int) -> list[int]:
        deleted = [lid for lid, l in self._labels.items() if l.pid == pid]
        for lid in deleted:
            del self._labels[lid]
        return deleted
