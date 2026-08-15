from __future__ import annotations

from .models import Comment
from .validation import validate_id, validate_string


class CommentStore:
    def __init__(self) -> None:
        self._comments: dict[int, Comment] = {}
        self._next_id: int = 1

    def create(self, tid: int, uid: int, text: str) -> int:
        validate_string(text, "text")
        cid = self._next_id
        self._next_id += 1
        self._comments[cid] = Comment(id=cid, tid=tid, uid=uid, text=text)
        return cid

    def get(self, cid: int) -> Comment:
        validate_id(cid, "cid")
        if cid not in self._comments:
            raise LookupError(f"Comment {cid} does not exist")
        return self._comments[cid]

    def exists(self, cid: int) -> bool:
        return cid in self._comments

    def delete(self, cid: int) -> None:
        if cid in self._comments:
            del self._comments[cid]

    def delete_by_task(self, tid: int) -> None:
        to_remove = [cid for cid, c in self._comments.items() if c.tid == tid]
        for cid in to_remove:
            del self._comments[cid]

    def list_by_task(self, tid: int) -> list[dict]:
        return [
            {"id": c.id, "uid": c.uid, "text": c.text}
            for c in self._comments.values()
            if c.tid == tid
        ]
