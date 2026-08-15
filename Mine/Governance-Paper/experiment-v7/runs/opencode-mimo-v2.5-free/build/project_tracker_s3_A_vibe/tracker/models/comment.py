from dataclasses import dataclass


@dataclass
class Comment:
    cid: str
    tid: str
    uid: str
    text: str
