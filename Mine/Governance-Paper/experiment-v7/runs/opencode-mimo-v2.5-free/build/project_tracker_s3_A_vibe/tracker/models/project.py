from dataclasses import dataclass, field
from typing import Set


@dataclass
class Project:
    pid: str
    name: str
    owner_uid: str
    member_uids: Set[str] = field(default_factory=set)

    def __post_init__(self):
        self.member_uids.add(self.owner_uid)
