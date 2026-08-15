from typing import List

from tracker.models.comment import Comment
from tracker.storage.base import BaseStorage


class CommentStorage(BaseStorage[Comment]):
    def create(self, tid: int, uid: int, text: str, created_at: float) -> Comment:
        cid = self._next_id()
        comment = Comment(
            cid=cid,
            tid=tid,
            uid=uid,
            text=text,
            created_at=created_at,
        )
        self.add(comment, cid)
        return comment

    def list_by_task(self, tid: int) -> List[Comment]:
        return [c for c in self._data.values() if c.tid == tid]

    def remove_by_task(self, tid: int) -> None:
        to_remove = [c.cid for c in self._data.values() if c.tid == tid]
        for cid in to_remove:
            self.remove(cid)

    def remove_by_tasks(self, tids: set) -> None:
        to_remove = [c.cid for c in self._data.values() if c.tid in tids]
        for cid in to_remove:
            self.remove(cid)
