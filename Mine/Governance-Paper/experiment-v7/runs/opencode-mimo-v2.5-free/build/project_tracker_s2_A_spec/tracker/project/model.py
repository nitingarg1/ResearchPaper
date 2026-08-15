from dataclasses import dataclass, field


@dataclass
class Project:
    id: int
    owner_id: int
    name: str
    members: set = field(default_factory=set)
