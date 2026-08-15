from typing import Dict, Optional, Set, List
from tracker.models import User, Project, Task, Comment, Label, TaskStatus


class InMemoryStorage:
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.projects: Dict[str, Project] = {}
        self.tasks: Dict[str, Task] = {}
        self.comments: Dict[str, Comment] = {}
        self.labels: Dict[str, Label] = {}
        self.task_comments: Dict[str, Set[str]] = {}
        self.task_labels: Dict[str, Set[str]] = {}
        self.project_labels: Dict[str, Set[str]] = {}
        self.project_tasks: Dict[str, Set[str]] = {}
        self.project_members: Dict[str, Set[str]] = {}

    # User methods
    def create_user(self, user: User) -> User:
        self.users[user.id] = user
        return user

    def get_user(self, uid: str) -> Optional[User]:
        return self.users.get(uid)

    def user_exists(self, uid: str) -> bool:
        return uid in self.users

    # Project methods
    def create_project(self, project: Project) -> Project:
        self.projects[project.id] = project
        self.project_members[project.id] = {project.owner_uid}
        self.project_labels[project.id] = set()
        self.project_tasks[project.id] = set()
        return project

    def get_project(self, pid: str) -> Optional[Project]:
        return self.projects.get(pid)

    def project_exists(self, pid: str) -> bool:
        return pid in self.projects

    def add_member(self, pid: str, uid: str):
        if pid not in self.project_members:
            self.project_members[pid] = set()
        self.project_members[pid].add(uid)

    def is_member(self, pid: str, uid: str) -> bool:
        return pid in self.project_members and uid in self.project_members[pid]

    def is_owner(self, pid: str, uid: str) -> bool:
        project = self.projects.get(pid)
        return project is not None and project.owner_uid == uid

    def get_members(self, pid: str) -> Set[str]:
        return self.project_members.get(pid, set())

    def delete_project(self, pid: str):
        if pid in self.projects:
            del self.projects[pid]
        if pid in self.project_members:
            del self.project_members[pid]
        if pid in self.project_labels:
            del self.project_labels[pid]
        if pid in self.project_tasks:
            del self.project_tasks[pid]

    # Task methods
    def create_task(self, task: Task) -> Task:
        self.tasks[task.id] = task
        self.task_comments[task.id] = set()
        self.task_labels[task.id] = set()
        if task.project_id not in self.project_tasks:
            self.project_tasks[task.project_id] = set()
        self.project_tasks[task.project_id].add(task.id)
        return task

    def get_task(self, tid: str) -> Optional[Task]:
        return self.tasks.get(tid)

    def task_exists(self, tid: str) -> bool:
        return tid in self.tasks

    def update_task(self, task: Task):
        task.updated_at = __import__('datetime').datetime.now()
        self.tasks[task.id] = task

    def delete_task(self, tid: str):
        if tid in self.tasks:
            task = self.tasks[tid]
            pid = task.project_id
            del self.tasks[tid]
            if tid in self.task_comments:
                for cid in self.task_comments[tid]:
                    if cid in self.comments:
                        del self.comments[cid]
                del self.task_comments[tid]
            if tid in self.task_labels:
                del self.task_labels[tid]
            if pid in self.project_tasks and tid in self.project_tasks[pid]:
                self.project_tasks[pid].discard(tid)

    def get_tasks_by_project(self, pid: str) -> list:
        task_ids = self.project_tasks.get(pid, set())
        return [self.tasks[tid] for tid in task_ids if tid in self.tasks]

    # Comment methods
    def create_comment(self, comment: Comment) -> Comment:
        self.comments[comment.id] = comment
        if comment.task_id not in self.task_comments:
            self.task_comments[comment.task_id] = set()
        self.task_comments[comment.task_id].add(comment.id)
        return comment

    def get_comment(self, cid: str) -> Optional[Comment]:
        return self.comments.get(cid)

    def get_comments_by_task(self, tid: str) -> list:
        comment_ids = self.task_comments.get(tid, set())
        return [self.comments[cid] for cid in comment_ids if cid in self.comments]

    # Label methods
    def create_label(self, label: Label) -> Label:
        self.labels[label.id] = label
        if label.project_id not in self.project_labels:
            self.project_labels[label.project_id] = set()
        self.project_labels[label.project_id].add(label.id)
        return label

    def get_label(self, lid: str) -> Optional[Label]:
        return self.labels.get(lid)

    def label_exists(self, lid: str) -> bool:
        return lid in self.labels

    def get_labels_by_project(self, pid: str) -> list:
        label_ids = self.project_labels.get(pid, set())
        return [self.labels[lid] for lid in label_ids if lid in self.labels]

    def attach_label_to_task(self, tid: str, lid: str):
        if tid not in self.task_labels:
            self.task_labels[tid] = set()
        self.task_labels[tid].add(lid)

    def get_task_labels(self, tid: str) -> list:
        label_ids = self.task_labels.get(tid, set())
        return [self.labels[lid] for lid in label_ids if lid in self.labels]

    def delete_labels_by_project(self, pid: str):
        label_ids = self.project_labels.get(pid, set())
        for lid in label_ids:
            if lid in self.labels:
                del self.labels[lid]
        if pid in self.project_labels:
            del self.project_labels[pid]

    # Cascade delete for project
    def cascade_delete_project(self, pid: str):
        # Delete tasks
        task_ids = self.project_tasks.get(pid, set()).copy()
        for tid in task_ids:
            self.delete_task(tid)
        
        # Delete labels
        self.delete_labels_by_project(pid)
        
        # Delete project
        self.delete_project(pid)


# Global storage instance
storage = InMemoryStorage()