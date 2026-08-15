from __future__ import annotations

from .models import Label
from .validation import validate_id, validate_string


class LabelStore:
    def __init__(self) -> None:
        self._labels: dict[int, Label] = {}
        self._next_id: int = 1

    def create(self, pid: int, name: str) -> int:
        validate_string(name, "name")
        for label in self._labels.values():
            if label.pid == pid and label.name == name:
                raise ValueError(
                    f"Label name {name!r} already exists in project {pid}"
                )
        lid = self._next_id
        self._next_id += 1
        self._labels[lid] = Label(id=lid, pid=pid, name=name)
        return lid

    def get(self, lid: int) -> Label:
        validate_id(lid, "lid")
        if lid not in self._labels:
            raise LookupError(f"Label {lid} does not exist")
        return self._labels[lid]

    def exists(self, lid: int) -> bool:
        return lid in self._labels

    def delete(self, lid: int) -> None:
        if lid in self._labels:
            del self._labels[lid]

    def delete_by_project(self, pid: int) -> None:
        to_remove = [lid for lid, l in self._labels.items() if l.pid == pid]
        for lid in to_remove:
            del self._labels[lid]

    def ids_by_project(self, pid: int) -> list[int]:
        return [
            lid
            for lid, label in self._labels.items()
            if label.pid == pid
        ]

    def get_many(self, lids: list[int]) -> list[dict]:
        result = []
        for lid in lids:
            if lid in self._labels:
                label = self._labels[lid]
                result.append({"id": label.id, "name": label.name})
        return result
