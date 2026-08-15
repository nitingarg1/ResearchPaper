from tracker.errors import NotFoundError, PermissionError
from tracker.models import Comment
from tracker.projects import is_member
from tracker.storage import InMemoryStorage
from tracker.tasks import get_task
from tracker.users import get_user
from tracker.validation import validate_non_empty_string


def add_comment(
    storage: InMemoryStorage, tid: int, uid: int, text: str
) -> int:
    task = get_task(storage, tid)
    get_user(storage, uid)
    if not is_member(storage, task.pid, uid):
        raise PermissionError("Commenter must be a project member")
    validate_non_empty_string(text, "text")
    cid = storage.next_cid()
    storage.comments[cid] = Comment(cid=cid, tid=tid, uid=uid, text=text)
    task.comment_ids.append(cid)
    return cid
