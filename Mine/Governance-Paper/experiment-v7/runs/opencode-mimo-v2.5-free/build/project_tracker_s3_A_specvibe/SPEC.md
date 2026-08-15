# Specification: `tracker` Python Package

## Overview

An in-memory multi-entity project tracker implemented as a Python package. Entities: Users, Projects, Tasks, Comments, Labels. Exposes a single facade class `Tracker` importable via `from tracker import Tracker`.

---

## Entities and Data Models

### User

| Field    | Type   | Description            |
|----------|--------|------------------------|
| id       | `int`  | Auto-incrementing ID   |
| name     | `str`  | Non-empty, non-whitespace-only string |

### Project

| Field   | Type   | Description                                   |
|---------|--------|-----------------------------------------------|
| id      | `int`  | Auto-incrementing ID                          |
| name    | `str`  | Non-empty, non-whitespace-only string          |
| owner_uid | `int` | Foreign key to User who created the project   |
| members | `set[int]` | Set of user IDs with project membership (always includes owner) |

### Task

| Field      | Type         | Description                                      |
|------------|--------------|--------------------------------------------------|
| id         | `int`        | Auto-incrementing ID                             |
| pid        | `int`        | Foreign key to Project                           |
| title      | `str`        | Non-empty, non-whitespace-only string            |
| creator_uid | `int`       | Foreign key to User who created the task         |
| assignee_uid | `int|None` | Foreign key to assigned User, or `None`          |
| status     | `str`        | One of `'todo'`, `'in_progress'`, `'done'`       |
| label_ids  | `set[int]`   | Set of attached Label IDs                        |

### Comment

| Field      | Type   | Description                    |
|------------|--------|--------------------------------|
| id         | `int`  | Auto-incrementing ID           |
| tid        | `int`  | Foreign key to Task            |
| uid        | `int`  | Foreign key to User            |
| text       | `str`  | Non-empty, non-whitespace-only string |

### Label

| Field | Type   | Description                                      |
|-------|--------|--------------------------------------------------|
| id    | `int`  | Auto-incrementing ID                             |
| pid   | `int`  | Foreign key to Project (labels are project-scoped) |
| name  | `str`  | Non-empty, non-whitespace-only string; unique per project |

---

## Status Workflow

Tasks have a status field with three possible values. The following transitions are legal:

```
todo          -> in_progress
in_progress   -> todo
in_progress   -> done
done          -> (terminal; no transitions allowed out of 'done')
```

Transitions **not** allowed:
- `todo` -> `done` (must go through `in_progress`)
- `done` -> `todo`
- `done` -> `in_progress`

Initial status for newly created tasks: `'todo'`.

---

## Public API

All methods live on the `Tracker` class.

### Constructor

```python
Tracker()
```
Creates a fresh, empty tracker instance.

---

### User Operations

#### `create_user(name) -> int`

- **Description**: Register a new user.
- **Parameters**: `name` (`str`) — user display name.
- **Returns**: Auto-incremented user ID.
- **Validation**:
  - `name` must be a `str`.
  - `name` must not be empty or whitespace-only.
- **Raises**: `ValueError` if validation fails.

---

### Project Operations

#### `create_project(owner_uid, name) -> int`

- **Description**: Create a new project. The owner is automatically a member.
- **Parameters**: `owner_uid` (`int`), `name` (`str`).
- **Returns**: Auto-incremented project ID.
- **Validation**:
  - `owner_uid` must reference an existing User.
  - `name` must be a non-empty, non-whitespace-only `str`.
- **Raises**: `ValueError` if validation fails; `LookupError` if user does not exist.

#### `add_member(pid, uid)`

- **Description**: Add a user to a project's member set.
- **Parameters**: `pid` (`int`), `uid` (`int`).
- **Permission**: Only the project owner may add members.
- **Validation**:
  - `pid` must reference an existing Project.
  - `uid` must reference an existing User.
- **Raises**: `ValueError` if caller is not the owner; `LookupError` if project or user does not exist.
- **Note**: The owner is already a member. Adding an existing member is a no-op (no error).

---

### Task Operations

#### `create_task(pid, title, creator_uid) -> int`

- **Description**: Create a new task in a project.
- **Parameters**: `pid` (`int`), `title` (`str`), `creator_uid` (`int`).
- **Returns**: Auto-incremented task ID.
- **Initial status**: `'todo'`.
- **Validation**:
  - `pid` must reference an existing Project.
  - `title` must be a non-empty, non-whitespace-only `str`.
  - `creator_uid` must reference an existing User who is a member of project `pid`.
- **Raises**: `ValueError` if validation fails; `LookupError` if project or user does not exist; `PermissionError` if creator is not a project member.

#### `assign_task(tid, uid)`

- **Description**: Assign a task to a user.
- **Parameters**: `tid` (`int`), `uid` (`int`).
- **Validation**:
  - `tid` must reference an existing Task.
  - `uid` must reference an existing User who is a member of the task's project.
- **Raises**: `LookupError` if task or user does not exist; `PermissionError` if assignee is not a project member.

#### `set_status(tid, status)`

- **Description**: Transition a task's status.
- **Parameters**: `tid` (`int`), `status` (`str`).
- **Allowed status values**: `'todo'`, `'in_progress'`, `'done'`.
- **Legal transitions** (see Status Workflow):
  - `todo` -> `in_progress`
  - `in_progress` -> `todo`
  - `in_progress` -> `done`
- **Raises**: `ValueError` if `status` is not one of the three allowed values or if the transition is illegal; `LookupError` if task does not exist.

#### `add_comment(tid, uid, text) -> int`

- **Description**: Add a comment to a task.
- **Parameters**: `tid` (`int`), `uid` (`int`), `text` (`str`).
- **Returns**: Auto-incremented comment ID.
- **Validation**:
  - `tid` must reference an existing Task.
  - `uid` must reference an existing User who is a member of the task's project.
  - `text` must be a non-empty, non-whitespace-only `str`.
- **Raises**: `ValueError` if validation fails; `LookupError` if task or user does not exist; `PermissionError` if commenter is not a project member.

#### `task_detail(tid) -> dict`

- **Description**: Retrieve full details of a task.
- **Parameters**: `tid` (`int`).
- **Returns**: A `dict` with keys:
  - `id` (`int`)
  - `pid` (`int`)
  - `title` (`str`)
  - `creator_uid` (`int`)
  - `assignee_uid` (`int` or `None`)
  - `status` (`str`)
  - `labels` (`list[dict]`) — each dict has `id` (`int`) and `name` (`str`)
  - `comments` (`list[dict]`) — each dict has `id` (`int`), `uid` (`int`), `text` (`str`)
- **Raises**: `LookupError` if task does not exist.

---

### Label Operations

#### `add_label(pid, name) -> int`

- **Description**: Create a label scoped to a project.
- **Parameters**: `pid` (`int`), `name` (`str`).
- **Returns**: Auto-incremented label ID.
- **Validation**:
  - `pid` must reference an existing Project.
  - `name` must be a non-empty, non-whitespace-only `str`.
  - Label names must be unique within a project (no duplicate names per project).
- **Raises**: `ValueError` if validation fails or label name already exists in the project; `LookupError` if project does not exist.

#### `attach_label(tid, lid)`

- **Description**: Attach a label to a task.
- **Parameters**: `tid` (`int`), `lid` (`int`).
- **Validation**:
  - `tid` must reference an existing Task.
  - `lid` must reference an existing Label.
  - The label must belong to the same project as the task.
- **Raises**: `LookupError` if task or label does not exist; `ValueError` if the label does not belong to the task's project.
- **Note**: Attaching an already-attached label is a no-op (no error).

---

### Query Operations

#### `list_tasks(pid, status=None) -> list[dict]`

- **Description**: List all tasks in a project, optionally filtered by status.
- **Parameters**: `pid` (`int`), `status` (`str` or `None`).
- **Returns**: A `list` of task summary dicts, each with keys:
  - `id` (`int`)
  - `title` (`str`)
  - `status` (`str`)
  - `assignee_uid` (`int` or `None`)
- If `status` is provided, only tasks with that status are returned.
- If `status` is `None`, all tasks in the project are returned.
- **Validation**: `pid` must reference an existing Project; `status` if provided must be one of `'todo'`, `'in_progress'`, `'done'`.
- **Raises**: `LookupError` if project does not exist; `ValueError` if status is invalid.

---

### Delete Operations

#### `delete_project(pid)`

- **Description**: Delete a project and cascade-delete all of its associated entities.
- **Parameters**: `pid` (`int`).
- **Cascade behavior**:
  1. Delete all **Comments** on all Tasks belonging to the project.
  2. Delete all **Tasks** belonging to the project.
  3. Delete all **Labels** belonging to the project.
  4. Delete the **Project** itself.
  5. The owner and member associations are removed with the project.
- **Validation**: `pid` must reference an existing Project.
- **Raises**: `LookupError` if project does not exist.

---

## Permission Rules

| Operation            | Rule                                                                   |
|----------------------|------------------------------------------------------------------------|
| `add_member`         | Only the project owner may add members.                                |
| `create_task`        | `creator_uid` must be a member of the project.                         |
| `assign_task`        | `uid` must be a member of the task's project.                          |
| `add_comment`        | `uid` must be a member of the task's project.                          |
| All other operations | No membership check required (but referential integrity must hold).    |

---

## Validation and Referential-Integrity Rules

1. **Foreign key checks**: Every ID referencing another entity must point to an existing entity. If not, raise `LookupError`.
2. **String validation**: All `name`, `title`, and `text` fields must be `str` type, non-empty, and contain at least one non-whitespace character.
3. **Enum validation**: Status must be exactly one of the three string literals. Label names must be unique per project.
4. **Referential integrity on delete**: `delete_project` must cascade completely. After deletion, no orphaned Tasks, Comments, or Labels referencing the deleted project should remain in the tracker's internal state.
5. **No-op idempotency**: Adding an already-existing member or attaching an already-attached label does not raise an error; it is silently ignored.
6. **Type enforcement**: IDs must be `int`. Passing wrong types should raise `TypeError` (or `ValueError` depending on implementation convention, but must be documented and consistent).

---

## Package Structure

```
tracker/
    __init__.py          # Exports `Tracker` class
    models.py            # Data classes or named tuples for User, Project, Task, Comment, Label
    validation.py        # Reusable validation functions (string checks, ID existence checks)
    user_store.py        # In-memory storage and operations for Users
    project_store.py     # In-memory storage and operations for Projects
    task_store.py        # In-memory storage and operations for Tasks
    comment_store.py     # In-memory storage and operations for Comments
    label_store.py       # In-memory storage and operations for Labels
    tracker.py           # Facade class `Tracker` composing all stores
```

---

## Error Types

- `ValueError` — invalid arguments (bad strings, invalid status values, illegal status transitions, duplicate label names, permission violations).
- `LookupError` — referenced entity does not exist.
- `TypeError` — wrong argument types (e.g., passing a `str` where an `int` is expected for an ID).

---

## Constraints and Invariants

1. An owner is always a member of their own project.
2. A task always belongs to exactly one project.
3. A comment always belongs to exactly one task.
4. A label always belongs to exactly one project.
5. Labels are project-scoped: a label cannot be attached to a task from a different project.
6. A task's `creator_uid` must be a project member at creation time; membership can theoretically change later (no retroactive enforcement is specified).
7. The tracker is entirely in-memory; no persistence, no concurrency considerations.
8. All auto-incrementing IDs start at 1 and increase monotonically per entity type, independently.
