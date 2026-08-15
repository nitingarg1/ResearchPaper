# Tracker Package Specification

## Overview

`tracker` is a Python package implementing an in-memory multi-entity project tracker. It exposes a single facade class `Tracker` importable via `from tracker import Tracker`.

---

## Entities and Data Models

### User
| Field  | Type    | Notes                    |
|--------|---------|--------------------------|
| id     | int     | Auto-incrementing, unique |
| name   | str     | Non-empty string         |

### Project
| Field    | Type    | Notes                              |
|----------|---------|------------------------------------|
| id       | int     | Auto-incrementing, unique          |
| owner_uid| int     | References a User.id              |
| name     | str     | Non-empty string                   |
| members  | set[int]| Set of User.id values; owner is implicitly a member |

### Task
| Field      | Type    | Notes                                |
|------------|---------|--------------------------------------|
| id         | int     | Auto-incrementing, unique            |
| pid        | int     | References a Project.id             |
| title      | str     | Non-empty string                     |
| creator_uid| int     | References a User.id; must be project member at creation |
| assignee_uid| int\|None| References a User.id; None if unassigned |
| status     | str     | One of 'todo', 'in_progress', 'done'; defaults to 'todo' |
| label_ids  | set[int]| Set of Label.id values              |

### Comment
| Field     | Type | Notes                         |
|-----------|------|-------------------------------|
| id        | int  | Auto-incrementing, unique     |
| task_id   | int  | References a Task.id          |
| author_uid| int  | References a User.id          |
| text      | str  | Non-empty string              |

### Label
| Field   | Type | Notes                            |
|---------|------|----------------------------------|
| id      | int  | Auto-incrementing, unique        |
| pid     | int  | References a Project.id          |
| name    | str  | Non-empty string; unique per project |

---

## Public API (Tracker class)

### `create_user(name: str) -> int`
Creates a new user. Returns the user id.

### `create_project(owner_uid: int, name: str) -> int`
Creates a new project owned by `owner_uid`. The owner is automatically added as a member. Returns the project id.

### `add_member(pid: int, uid: int) -> None`
Adds user `uid` as a member of project `pid`. Only the project owner may call this.

### `create_task(pid: int, title: str, creator_uid: int) -> int`
Creates a task in project `pid`. The creator must be a project member. Returns the task id.

### `assign_task(tid: int, uid: int) -> None`
Assigns task `tid` to user `uid`. The assignee must be a project member.

### `set_status(tid: int, status: str) -> None`
Sets task `tid` to `status`. Legal status values: `'todo'`, `'in_progress'`, `'done'`. Only the transitions defined in the Status Workflow are permitted.

### `add_comment(tid: int, uid: int, text: str) -> int`
Adds a comment to task `tid` by user `uid`. The commenter must be a project member. Returns the comment id.

### `add_label(pid: int, name: str) -> int`
Creates a label in project `pid`. Label names must be unique within a project. Returns the label id.

### `attach_label(tid: int, lid: int) -> None`
Attaches label `lid` to task `tid`. The task and label must belong to the same project.

### `list_tasks(pid: int, status: str | None = None) -> list[dict]`
Returns a list of task dicts for project `pid`. If `status` is provided, filters to tasks with that status. Each dict contains the task's fields.

### `delete_project(pid: int) -> None`
Deletes project `pid` and all of its associated data (tasks, comments, labels).

### `task_detail(tid: int) -> dict`
Returns a dict with all fields of task `tid`: id, pid, title, creator_uid, assignee_uid, status, labels (list of label dicts), comments (list of comment dicts).

---

## Permission Rules

| Operation         | Rule                                                                 |
|-------------------|----------------------------------------------------------------------|
| `add_member`      | Caller must be the project owner. Implicitly, the owner is always a member. |
| `create_task`     | `creator_uid` must be a member of the target project.               |
| `assign_task`     | `uid` (assignee) must be a member of the task's project.            |
| `add_comment`     | `uid` must be a member of the task's project.                       |
| `attach_label`    | The task and the label must belong to the same project.             |
| `set_status`      | Any project member may call this (no additional restriction beyond status workflow). |
| `list_tasks`      | No permission check; any caller may list tasks of any project.      |
| `task_detail`     | No permission check; any caller may view any task's details.        |
| `delete_project`  | No explicit owner restriction (any caller may delete).              |

If a permission rule is violated, raise a `ValueError` with an appropriate message.

---

## Status Workflow and Legal Transitions

Valid statuses: `'todo'`, `'in_progress'`, `'done'`.

Legal transitions (from -> to):

| From         | Allowed targets               |
|--------------|-------------------------------|
| `'todo'`     | `'in_progress'`               |
| `'in_progress'` | `'todo'`, `'done'`         |
| `'done'`     | `'in_progress'`               |

Attempting an illegal transition (e.g., `'todo'` -> `'done'` directly, or `'done'` -> `'todo'`) raises a `ValueError`.

The initial status of a newly created task is `'todo'`.

---

## Cascade-Delete Behavior

When `delete_project(pid)` is called:

1. All **Tasks** belonging to `pid` are deleted.
2. All **Comments** on those tasks are deleted (via the task deletion).
3. All **Labels** belonging to `pid` are deleted.
4. Any label attachments on deleted tasks become irrelevant (tasks no longer exist).
5. The project record itself is deleted.
6. Users and their membership records are **not** deleted. The project's entry is removed from each member's membership tracking.

After deletion, any references to the deleted project id or its child entities become invalid and should raise `ValueError` on access.

---

## Validation and Referential-Integrity Rules

### ID Uniqueness
- All auto-generated IDs (User, Project, Task, Comment, Label) are unique integers.
- IDs are never reused even after deletion.

### Referential Integrity
- `create_project(owner_uid)` — `owner_uid` must reference an existing User.
- `create_task(pid, ...)` — `pid` must reference an existing Project.
- `create_task(..., creator_uid)` — `creator_uid` must reference an existing User and must be a member of the target project.
- `assign_task(tid, uid)` — `tid` must reference an existing Task; `uid` must reference an existing User and must be a member of the task's project.
- `add_comment(tid, uid, ...)` — `tid` must reference an existing Task; `uid` must reference an existing User and must be a member of the task's project.
- `add_label(pid, ...)` — `pid` must reference an existing Project.
- `attach_label(tid, lid)` — `tid` must reference an existing Task; `lid` must reference an existing Label; both must belong to the same project.
- `set_status(tid, ...)` — `tid` must reference an existing Task.
- `list_tasks(pid, ...)` — `pid` must reference an existing Project.
- `task_detail(tid)` — `tid` must reference an existing Task.
- `delete_project(pid)` — `pid` must reference an existing Project.

### String Validation
- All name/title/text fields must be non-empty strings (after stripping whitespace). Empty or whitespace-only strings raise `ValueError`.
- Label names must be unique within a project (no duplicate label names per project).

### Member Validation
- `add_member(pid, uid)` — both `pid` and `uid` must reference existing entities. Adding an already-existing member is a no-op (no error).
- A project owner is always a member; adding the owner explicitly is also a no-op.

---

## Package Structure (Recommended)

```
tracker/
├── __init__.py          # Exports Tracker facade
├── models.py            # Data classes or dicts for each entity
├── validation.py        # Shared validation helpers
├── user.py              # User model + storage
├── project.py           # Project model + storage + membership logic
├── task.py              # Task model + storage
├── comment.py           # Comment model + storage
├── label.py             # Label model + storage
└── tracker.py           # Tracker facade class orchestrating all modules
```

The top-level `from tracker import Tracker` resolves to `tracker.tracker.Tracker` (or re-exported in `__init__.py`).

---

## Error Handling

All invalid operations raise `ValueError` with a descriptive message. No custom exception classes are required, though the package may define them if desired.

---

## Implementation Notes

- All state is held in-memory (Python dicts/sets/lists). No persistence.
- IDs are generated via a simple counter per entity type (or a global counter).
- Thread-safety is not required.
- No external dependencies beyond the Python standard library.
