from dataclasses import dataclass
from datetime import datetime


@dataclass
class Label:
    id: str
    project_id: str
    name: str
    created_at: datetime