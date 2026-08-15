from dataclasses import dataclass


@dataclass
class Comment:
    cid: int
    tid: int
    uid: int
    text: str
    created_at: float = 0.0
