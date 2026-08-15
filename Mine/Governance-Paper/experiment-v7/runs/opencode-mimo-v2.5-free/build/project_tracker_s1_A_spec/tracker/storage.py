from typing import Dict, List, Optional
from tracker.models import User, Project, Task, Comment, Label


class Storage:
    def __init__(self) -> None:
        self.users: Dict[str, User] = {}
        self.projects: Dict[str, Project] = {}
        self.tasks: Dict[str, Task] = {}
        self.comments: Dict[str, Comment] = {}
        self.labels: Dict[str, Label] = {}

        self._user_counter = 0
        self._project_counter = 0
        self._task_counter = 0
        self._comment_counter = 0
        self._label_counter = 0

    def next_id(self, prefix: str) -> str:
        if prefix == "u":
            self._user_counter += 1
            return f"u{self._user_counter}"
        elif prefix == "p":
            self._project_counter += 1
            return f"p{self._project_counter}"
        elif prefix == "t":
            self._task_counter += 1
            return f"t{self._task_counter}"
        elif prefix == "c":
            self._comment_counter += 1
            return f"c{self._comment_counter}"
        elif prefix == "l":
            self._label_counter += 1
            return f"l{self._label_counter}"
        else:
            raise ValueError(f"Unknown prefix: {prefix}")

    def get_user(self, uid: str) -> Optional[User]:
        return self.users.get(uid)

    def get_project(self, pid: str) -> Optional[Project]:
        return self.projects.get(pid)

    def get_task(self, tid: str) -> Optional[Task]:
        return self.tasks.get(tid)

    def get_comment(self, cid: str) -> Optional[Comment]:
        return self.comments.get(cid)

    def get_label(self, lid: str) -> Optional[Label]:
        return self.labels.get(lid)
