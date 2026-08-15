from typing import Optional, List, Dict
from tracker.storage import Storage
from tracker.models import Task
from tracker.validation import validate_name, validate_status


def create_task(
    storage: Storage, pid: str, title: str, creator_uid: str
) -> str:
    project = storage.get_project(pid)
    if project is None:
        raise ValueError(f"Project '{pid}' does not exist")
    creator = storage.get_user(creator_uid)
    if creator is None:
        raise ValueError(f"User '{creator_uid}' does not exist")
    validate_name(title, "Task")
    if creator_uid not in project.members:
        raise ValueError(
            f"User '{creator_uid}' is not a member of project '{pid}'"
        )
    tid = storage.next_id("t")
    task = Task(
        id=tid,
        project_id=pid,
        title=title,
        creator_id=creator_uid,
    )
    storage.tasks[tid] = task
    return tid


def assign_task(storage: Storage, tid: str, uid: str) -> None:
    task = storage.get_task(tid)
    if task is None:
        raise ValueError(f"Task '{tid}' does not exist")
    user = storage.get_user(uid)
    if user is None:
        raise ValueError(f"User '{uid}' does not exist")
    project = storage.get_project(task.project_id)
    if project is None:
        raise ValueError(f"Project '{task.project_id}' does not exist")
    if uid not in project.members:
        raise ValueError(
            f"User '{uid}' is not a member of project '{task.project_id}'"
        )
    task.assignee_id = uid


def set_status(storage: Storage, tid: str, status: str) -> None:
    task = storage.get_task(tid)
    if task is None:
        raise ValueError(f"Task '{tid}' does not exist")
    validate_status(status)
    if task.status == status:
        raise ValueError(
            f"Cannot transition from '{task.status}' to '{task.status}'"
        )

    allowed = {
        "todo": {"in_progress"},
        "in_progress": {"todo", "done"},
        "done": set(),
    }
    if status not in allowed[task.status]:
        raise ValueError(
            f"Cannot transition from '{task.status}' to '{status}'"
        )
    task.status = status


def add_comment(
    storage: Storage, tid: str, uid: str, text: str
) -> str:
    task = storage.get_task(tid)
    if task is None:
        raise ValueError(f"Task '{tid}' does not exist")
    user = storage.get_user(uid)
    if user is None:
        raise ValueError(f"User '{uid}' does not exist")
    project = storage.get_project(task.project_id)
    if project is None:
        raise ValueError(f"Project '{task.project_id}' does not exist")
    if uid not in project.members:
        raise ValueError(
            f"User '{uid}' is not a member of project '{task.project_id}'"
        )
    from tracker.validation import validate_text
    validate_text(text)
    cid = storage.next_id("c")
    from tracker.models import Comment
    comment = Comment(id=cid, task_id=tid, author_id=uid, text=text)
    storage.comments[cid] = comment
    return cid


def attach_label(storage: Storage, tid: str, lid: str) -> None:
    task = storage.get_task(tid)
    if task is None:
        raise ValueError(f"Task '{tid}' does not exist")
    label = storage.get_label(lid)
    if label is None:
        raise ValueError(f"Label '{lid}' does not exist")
    if label.project_id != task.project_id:
        raise ValueError(
            f"Label '{lid}' belongs to project '{label.project_id}' "
            f"but task '{tid}' belongs to project '{task.project_id}'"
        )
    if lid not in task.label_ids:
        task.label_ids.append(lid)


def list_tasks(
    storage: Storage, pid: str, status: Optional[str] = None
) -> List[Dict]:
    project = storage.get_project(pid)
    if project is None:
        raise ValueError(f"Project '{pid}' does not exist")
    if status is not None:
        validate_status(status)
    result = []
    for task in storage.tasks.values():
        if task.project_id != pid:
            continue
        if status is not None and task.status != status:
            continue
        result.append(
            {
                "id": task.id,
                "project_id": task.project_id,
                "title": task.title,
                "creator_id": task.creator_id,
                "assignee_id": task.assignee_id,
                "status": task.status,
                "label_ids": list(task.label_ids),
            }
        )
    return result


def task_detail(storage: Storage, tid: str) -> Dict:
    task = storage.get_task(tid)
    if task is None:
        raise ValueError(f"Task '{tid}' does not exist")
    label_names = []
    for lid in task.label_ids:
        label = storage.get_label(lid)
        if label is not None:
            label_names.append(label.name)
    comments = []
    for comment in storage.comments.values():
        if comment.task_id == tid:
            comments.append(
                {
                    "id": comment.id,
                    "author_id": comment.author_id,
                    "text": comment.text,
                }
            )
    return {
        "id": task.id,
        "project_id": task.project_id,
        "title": task.title,
        "creator_id": task.creator_id,
        "assignee_id": task.assignee_id,
        "status": task.status,
        "labels": label_names,
        "comments": comments,
    }
