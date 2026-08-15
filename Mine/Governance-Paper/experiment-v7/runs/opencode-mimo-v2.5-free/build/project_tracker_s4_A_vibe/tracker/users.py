from .models import User


class UserStore:
    def __init__(self):
        self._users: dict[int, User] = {}
        self._next_id = 1

    def create(self, name: str) -> int:
        uid = self._next_id
        self._next_id += 1
        self._users[uid] = User(uid=uid, name=name)
        return uid

    def get(self, uid: int) -> User:
        if uid not in self._users:
            raise KeyError(f"User {uid} not found")
        return self._users[uid]

    def exists(self, uid: int) -> bool:
        return uid in self._users
