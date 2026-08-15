from typing import Dict

from tracker.label.model import Label


class LabelStorage:
    def __init__(self) -> None:
        self._labels: Dict[int, Label] = {}
        self._next_id: int = 1

    def add(self, project_id: int, name: str) -> int:
        label = Label(id=self._next_id, project_id=project_id, name=name)
        self._labels[label.id] = label
        self._next_id += 1
        return label.id

    def get(self, lid: int) -> Label:
        label = self._labels.get(lid)
        if label is None:
            raise LookupError(f"Label {lid} not found")
        return label

    def exists(self, lid: int) -> bool:
        return lid in self._labels

    def exists_name_in_project(self, project_id: int, name: str) -> bool:
        return any(
            l.project_id == project_id and l.name == name
            for l in self._labels.values()
        )

    def delete_by_project(self, project_id: int) -> None:
        to_delete = [lid for lid, l in self._labels.items() if l.project_id == project_id]
        for lid in to_delete:
            del self._labels[lid]
