from typing import Dict

from tracker.user.model import User


class UserStorage:
    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_id: int = 1

    def add(self, name: str) -> int:
        user = User(id=self._next_id, name=name)
        self._users[user.id] = user
        self._next_id += 1
        return user.id

    def get(self, uid: int) -> User:
        user = self._users.get(uid)
        if user is None:
            raise LookupError(f"User {uid} not found")
        return user

    def exists(self, uid: int) -> bool:
        return uid in self._users
