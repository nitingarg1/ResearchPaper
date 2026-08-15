from dataclasses import dataclass


@dataclass
class Comment:
    id: int
    task_id: int
    user_id: int
    text: str
