from .models import Label


class LabelStore:
    def __init__(self):
        self._labels: dict[int, Label] = {}
        self._next_id = 1

    def create(self, pid: int, name: str) -> int:
        lid = self._next_id
        self._next_id += 1
        self._labels[lid] = Label(lid=lid, pid=pid, name=name)
        return lid

    def get(self, lid: int) -> Label:
        if lid not in self._labels:
            raise KeyError(f"Label {lid} not found")
        return self._labels[lid]

    def exists(self, lid: int) -> bool:
        return lid in self._labels

    def delete_by_project(self, pid: int) -> list[Label]:
        to_delete = [l for l in self._labels.values() if l.pid == pid]
        for label in to_delete:
            del self._labels[label.lid]
        return to_delete
