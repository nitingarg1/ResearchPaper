from .models import Comment


class CommentStore:
    def __init__(self):
        self._comments: dict[int, Comment] = {}
        self._next_id = 1

    def create(self, tid: int, uid: int, text: str) -> int:
        cid = self._next_id
        self._next_id += 1
        self._comments[cid] = Comment(cid=cid, tid=tid, uid=uid, text=text)
        return cid

    def get(self, cid: int) -> Comment:
        if cid not in self._comments:
            raise KeyError(f"Comment {cid} not found")
        return self._comments[cid]

    def list_by_task(self, tid: int) -> list[Comment]:
        return [c for c in self._comments.values() if c.tid == tid]

    def delete_by_task(self, tid: int) -> list[Comment]:
        to_delete = [c for c in self._comments.values() if c.tid == tid]
        for comment in to_delete:
            del self._comments[comment.cid]
        return to_delete

    def delete_by_project(self, tids: set[int]) -> None:
        to_delete = [
            c
            for c in self._comments.values()
            if c.tid in tids
        ]
        for comment in to_delete:
            del self._comments[comment.cid]
