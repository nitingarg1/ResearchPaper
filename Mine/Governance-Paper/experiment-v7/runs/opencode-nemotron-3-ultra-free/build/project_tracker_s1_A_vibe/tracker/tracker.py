import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

from tracker.storage import storage
from tracker.models import User, Project, Task, Comment, Label, TaskStatus
from tracker.validation import (
    validate_user_name,
    validate_project_name,
    validate_owner,
    validate_task_title,
    validate_creator,
    validate_assignee,
    validate_status,
    validate_status_transition,
    validate_comment_text,
    validate_label_name,
)
from tracker.exceptions import (
    ValidationError,
    PermissionError,
    NotFoundError,
    InvalidTransitionError,
    ReferentialIntegrityError,
)


class Tracker:
    """Main facade for the project tracker."""

    def create_user(self, name: str) -> User:
        name = validate_user_name(name)
        uid = str(uuid.uuid4())
        user = User(id=uid, name=name, created_at=datetime.now())
        storage.create_user(user)
        return user

    def get_user(self, uid: str) -> Optional[User]:
        return storage.get_user(uid)

    def user_exists(self, uid: str) -> bool:
        return storage.user_exists(uid)

    def list_users(self) -> List[User]:
        return storage.list_users()

    def create_project(self, name: str, owner_uid: str) -> Project:
        name = validate_project_name(name)
        owner_uid = validate_owner(owner_uid)
        
        pid = str(uuid.uuid4())
        project = Project(
            id=pid,
            name=name,
            owner_uid=owner_uid,
            created_at=datetime.now(),
        )
        storage.create_project(project)
        storage.add_member(pid, owner_uid)
        return project

    def get_project(self, pid: str) -> Optional[Project]:
        return storage.get_project(pid)

    def project_exists(self, pid: str) -> bool:
        return storage.project_exists(pid)

    def list_projects(self) -> List[Project]:
        return storage.list_projects()

    def get_projects_for_user(self, uid: str) -> List[Project]:
        return storage.get_projects_for_user(uid)

    def add_member(self, pid: str, uid: str, actor_uid: str) -> None:
        project = storage.get_project(pid)
        if project is None:
            raise NotFoundError(f"Project '{pid}' not found")
        if project.owner_uid != actor_uid:
            raise PermissionError("Only project owner can add members")
        if not storage.user_exists(uid):
            raise ValidationError(f"User '{uid}' does not exist")
        storage.add_member(pid, uid)

    def remove_member(self, pid: str, uid: str, actor_uid: str) -> None:
        project = storage.get_project(pid)
        if project is None:
            raise NotFoundError(f"Project '{pid}' not found")
        if project.owner_uid != actor_uid:
            raise PermissionError("Only project owner can remove members")
        if uid == project.owner_uid:
            raise ValidationError("Cannot remove project owner")
        storage.remove_member(pid, uid)

    def list_members(self, pid: str) -> List[User]:
        project = storage.get_project(pid)
        if project is None:
            raise NotFoundError(f"Project '{pid}' not found")
        member_uids = storage.get_members(pid)
        return [storage.get_user(uid) for uid in member_uids if storage.get_user(uid) is not None]

    def is_member(self, pid: str, uid: str) -> bool:
        return storage.is_member(pid, uid)

    def create_task(self, title: str, project_id: str, creator_uid: str, assignee_uid: Optional[str] = None) -> Task:
        title = validate_task_title(title)
        creator_uid = validate_creator(project_id, creator_uid)
        
        if assignee_uid is not None:
            assignee_uid = validate_assignee(project_id, assignee_uid)
        
        tid = str(uuid.uuid4())
        now = datetime.now()
        task = Task(
            id=tid,
            title=title,
            project_id=project_id,
            creator_uid=creator_uid,
            assignee_uid=assignee_uid,
            status=TaskStatus.TODO,
            created_at=now,
            updated_at=now,
        )
        storage.create_task(task)
        return task

    def get_task(self, tid: str) -> Optional[Task]:
        return storage.get_task(tid)

    def task_exists(self, tid: str) -> bool:
        return storage.task_exists(tid)

    def list_tasks(self, project_id: Optional[str] = None, assignee_uid: Optional[str] = None, status: Optional[str] = None) -> List[Task]:
        tasks = storage.list_tasks(project_id, assignee_uid, status)
        return tasks

    def update_task_title(self, tid: str, title: str, actor_uid: str) -> Task:
        task = storage.get_task(tid)
        if task is None:
            raise NotFoundError(f"Task '{tid}' not found")
        if task.creator_uid != actor_uid:
            raise PermissionError("Only task creator can update title")
        title = validate_task_title(title)
        task.title = title
        task.updated_at = datetime.now()
        storage.update_task(task)
        return task

    def update_task_status(self, tid: str, status: str, actor_uid: str) -> Task:
        task = storage.get_task(tid)
        if task is None:
            raise NotFoundError(f"Task '{tid}' not found")
        if task.assignee_uid != actor_uid and task.creator_uid != actor_uid:
            raise PermissionError("Only assignee or creator can update status")
        new_status = validate_status_transition(task.status, status)
        task.status = new_status
        task.updated_at = datetime.now()
        storage.update_task(task)
        return task

    def assign_task(self, tid: str, assignee_uid: str, actor_uid: str) -> Task:
        task = storage.get_task(tid)
        if task is None:
            raise NotFoundError(f"Task '{tid}' not found")
        if task.creator_uid != actor_uid:
            raise PermissionError("Only task creator can assign tasks")
        if not storage.is_member(task.project_id, actor_uid):
            raise PermissionError("Only project members can assign tasks")
        assignee_uid = validate_assignee(task.project_id, assignee_uid)
        task.assignee_uid = assignee_uid
        task.updated_at = datetime.now()
        storage.update_task(task)
        return task

    def delete_task(self, tid: str, actor_uid: str) -> None:
        task = storage.get_task(tid)
        if task is None:
            raise NotFoundError(f"Task '{tid}' not found")
        if task.creator_uid != actor_uid:
            raise PermissionError("Only task creator can delete task")
        storage.delete_task(tid)

    def add_comment(self, task_id: str, author_uid: str, text: str) -> Comment:
        task = storage.get_task(task_id)
        if task is None:
            raise NotFoundError(f"Task '{task_id}' not found")
        if not storage.is_member(task.project_id, author_uid):
            raise PermissionError("Only project members can comment")
        text = validate_comment_text(text)
        
        cid = str(uuid.uuid4())
        now = datetime.now()
        comment = Comment(
            id=cid,
            task_id=task_id,
            author_uid=author_uid,
            text=text,
            created_at=now,
        )
        storage.create_comment(comment)
        return comment

    def get_comment(self, cid: str) -> Optional[Comment]:
        return storage.get_comment(cid)

    def list_comments(self, task_id: str) -> List[Comment]:
        return storage.get_comments_by_task(task_id)

    def create_label(self, project_id: str, name: str, actor_uid: str) -> Label:
        project = storage.get_project(project_id)
        if project is None:
            raise NotFoundError(f"Project '{project_id}' not found")
        if project.owner_uid != actor_uid:
            raise PermissionError("Only project owner can create labels")
        name = validate_label_name(name)
        
        lid = str(uuid.uuid4())
        label = Label(
            id=lid,
            project_id=project_id,
            name=name,
            created_at=datetime.now(),
        )
        storage.create_label(label)
        return label

    def get_label(self, lid: str) -> Optional[Label]:
        return storage.get_label(lid)

    def list_labels(self, project_id: str) -> List[Label]:
        return storage.get_labels_by_project(project_id)

    def add_label_to_task(self, task_id: str, label_id: str, actor_uid: str) -> None:
        task = storage.get_task(task_id)
        if task is None:
            raise NotFoundError(f"Task '{task_id}' not found")
        if task.creator_uid != actor_uid:
            raise PermissionError("Only task creator can add labels")
        label = storage.get_label(label_id)
        if label is None:
            raise NotFoundError(f"Label '{label_id}' not found")
        if label.project_id != task.project_id:
            raise ValidationError("Label does not belong to the task's project")
        storage.attach_label_to_task(task_id, label_id)

    def remove_label_from_task(self, task_id: str, label_id: str, actor_uid: str) -> None:
        task = storage.get_task(task_id)
        if task is None:
            raise NotFoundError(f"Task '{task_id}' not found")
        if task.creator_uid != actor_uid:
            raise PermissionError("Only task creator can remove labels")
        storage.detach_label_from_task(task_id, label_id)

    def get_task_labels(self, task_id: str) -> List[Label]:
        task = storage.get_task(task_id)
        if task is None:
            raise NotFoundError(f"Task '{task_id}' not found")
        return storage.get_task_labels(task_id)

    def add_label(self, project_id: str, name: str, actor_uid: str) -> Label:
        return self.create_label(project_id, name, actor_uid)

    def attach_label(self, task_id: str, label_id: str, actor_uid: str) -> None:
        return self.add_label_to_task(task_id, label_id, actor_uid)

    def detach_label(self, task_id: str, label_id: str, actor_uid: str) -> None:
        return self.remove_label_from_task(task_id, label_id, actor_uid)

    def delete_project(self, pid: str, actor_uid: str) -> None:
        project = storage.get_project(pid)
        if project is None:
            raise NotFoundError(f"Project '{pid}' not found")
        if project.owner_uid != actor_uid:
            raise PermissionError("Only project owner can delete project")
        storage.cascade_delete_project(pid)