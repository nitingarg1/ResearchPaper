from dataclasses import dataclass
from datetime import datetime


@dataclass
class Project:
    id: str
    name: str
    owner_uid: str
    created_at: datetime