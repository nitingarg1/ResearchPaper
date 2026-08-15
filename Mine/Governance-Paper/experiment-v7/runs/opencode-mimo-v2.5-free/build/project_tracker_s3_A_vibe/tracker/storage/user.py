from typing import Dict
from tracker.models.user import User


class UserStorage:
    def __init__(self):
        self._users: Dict[str, User] = {}
        self._next_id = 1

    def add(self, name: str) -> str:
        uid = str(self._next_id)
        self._next_id += 1
        self._users[uid] = User(uid=uid, name=name)
        return uid

    def get(self, uid: str) -> User:
        user = self._users.get(uid)
        if not user:
            raise KeyError(f"User '{uid}' not found")
        return user

    def exists(self, uid: str) -> bool:
        return uid in self._users

    def remove(self, uid: str):
        if uid not in self._users:
            raise KeyError(f"User '{uid}' not found")
        del self._users[uid]
