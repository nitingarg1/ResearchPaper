from __future__ import annotations

from tracker.models import User
from tracker.validation import validate_non_empty_string


class UserStore:
    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._next_id: int = 1

    def create(self, name: str) -> int:
        validate_non_empty_string(name, "name")
        uid = self._next_id
        self._next_id += 1
        self._users[uid] = User(id=uid, name=name)
        return uid

    def get(self, uid: int) -> User:
        if uid not in self._users:
            raise ValueError(f"User {uid} does not exist")
        return self._users[uid]

    def exists(self, uid: int) -> bool:
        return uid in self._users
