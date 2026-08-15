from tracker.storage import Storage
from tracker.models import User
from tracker.validation import validate_name


def create_user(storage: Storage, name: str) -> str:
    validate_name(name, "User")
    uid = storage.next_id("u")
    user = User(id=uid, name=name)
    storage.users[uid] = user
    return uid
