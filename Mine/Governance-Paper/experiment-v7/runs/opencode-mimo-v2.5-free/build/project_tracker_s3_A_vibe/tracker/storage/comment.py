from typing import Dict, List
from tracker.models.comment import Comment


class CommentStorage:
    def __init__(self):
        self._comments: Dict[str, Comment] = {}
        self._next_id = 1

    def add(self, tid: str, uid: str, text: str) -> str:
        cid = str(self._next_id)
        self._next_id += 1
        self._comments[cid] = Comment(cid=cid, tid=tid, uid=uid, text=text)
        return cid

    def get(self, cid: str) -> Comment:
        comment = self._comments.get(cid)
        if not comment:
            raise KeyError(f"Comment '{cid}' not found")
        return comment

    def list_by_task(self, tid: str) -> List[Comment]:
        return [c for c in self._comments.values() if c.tid == tid]

    def remove_by_task(self, tid: str) -> List[str]:
        removed = [cid for cid, c in self._comments.items() if c.tid == tid]
        for cid in removed:
            del self._comments[cid]
        return removed

    def remove_by_tasks(self, tids: List[str]) -> List[str]:
        tid_set = set(tids)
        removed = [cid for cid, c in self._comments.items() if c.tid in tid_set]
        for cid in removed:
            del self._comments[cid]
        return removed
