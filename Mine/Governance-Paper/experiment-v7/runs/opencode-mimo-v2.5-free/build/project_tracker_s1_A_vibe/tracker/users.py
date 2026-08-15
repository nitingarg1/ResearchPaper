from tracker.errors import NotFoundError
from tracker.models import User
from tracker.storage import InMemoryStorage
from tracker.validation import validate_non_empty_string


def create_user(storage: InMemoryStorage, name: str) -> int:
    validate_non_empty_string(name, "name")
    uid = storage.next_uid()
    storage.users[uid] = User(uid=uid, name=name)
    return uid


def get_user(storage: InMemoryStorage, uid: int) -> User:
    user = storage.users.get(uid)
    if user is None:
        raise NotFoundError(f"User {uid} not found")
    return user
