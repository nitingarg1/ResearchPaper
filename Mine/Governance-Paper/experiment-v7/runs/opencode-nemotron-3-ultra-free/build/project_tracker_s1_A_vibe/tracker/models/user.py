from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    id: str
    name: str
    created_at: datetime