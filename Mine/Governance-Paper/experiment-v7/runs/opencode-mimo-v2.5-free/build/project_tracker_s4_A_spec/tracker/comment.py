from __future__ import annotations

from tracker.models import Comment
from tracker.validation import validate_non_empty_string


class CommentStore:
    def __init__(self) -> None:
        self._comments: dict[int, Comment] = {}
        self._next_id: int = 1

    def create(self, task_id: int, author_uid: int, text: str) -> int:
        validate_non_empty_string(text, "text")
        cid = self._next_id
        self._next_id += 1
        comment = Comment(id=cid, task_id=task_id, author_uid=author_uid, text=text)
        self._comments[cid] = comment
        return cid

    def get(self, cid: int) -> Comment:
        if cid not in self._comments:
            raise ValueError(f"Comment {cid} does not exist")
        return self._comments[cid]

    def delete_by_task(self, task_id: int) -> list[int]:
        deleted = [cid for cid, c in self._comments.items() if c.task_id == task_id]
        for cid in deleted:
            del self._comments[cid]
        return deleted

    def list_by_task(self, task_id: int) -> list[Comment]:
        return [c for c in self._comments.values() if c.task_id == task_id]

    def delete_by_tasks(self, task_ids: set[int]) -> None:
        to_delete = [cid for cid, c in self._comments.items() if c.task_id in task_ids]
        for cid in to_delete:
            del self._comments[cid]
