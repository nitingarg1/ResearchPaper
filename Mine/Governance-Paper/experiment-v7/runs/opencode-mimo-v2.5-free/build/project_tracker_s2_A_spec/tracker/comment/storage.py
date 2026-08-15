from typing import Dict

from tracker.comment.model import Comment


class CommentStorage:
    def __init__(self) -> None:
        self._comments: Dict[int, Comment] = {}
        self._next_id: int = 1

    def add(self, task_id: int, user_id: int, text: str) -> int:
        comment = Comment(id=self._next_id, task_id=task_id, user_id=user_id, text=text)
        self._comments[comment.id] = comment
        self._next_id += 1
        return comment.id

    def get(self, cid: int) -> Comment:
        comment = self._comments.get(cid)
        if comment is None:
            raise LookupError(f"Comment {cid} not found")
        return comment

    def exists(self, cid: int) -> bool:
        return cid in self._comments

    def delete_by_task(self, task_id: int) -> None:
        to_delete = [cid for cid, c in self._comments.items() if c.task_id == task_id]
        for cid in to_delete:
            del self._comments[cid]
