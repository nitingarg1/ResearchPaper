from tracker.models.user import User
from tracker.storage.base import BaseStorage


class UserStorage(BaseStorage[User]):
    def create(self, name: str) -> User:
        uid = self._next_id()
        user = User(uid=uid, name=name)
        self.add(user, uid)
        return user
