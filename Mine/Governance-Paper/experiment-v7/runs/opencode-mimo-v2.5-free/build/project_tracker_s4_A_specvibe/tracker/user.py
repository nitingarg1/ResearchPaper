from tracker.models import User
from tracker.storage import Storage
from tracker.validation import validate_str


def create_user(storage: Storage, name: str) -> int:
    cleaned = validate_str(name, "name")
    uid = storage.next_user_id()
    storage.users[uid] = User(id=uid, name=cleaned)
    return uid
