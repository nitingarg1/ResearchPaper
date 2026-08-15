from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


@dataclass
class Task:
    id: str
    title: str
    project_id: str
    creator_uid: str
    assignee_uid: Optional[str]
    status: TaskStatus
    created_at: datetime
    updated_at: datetime