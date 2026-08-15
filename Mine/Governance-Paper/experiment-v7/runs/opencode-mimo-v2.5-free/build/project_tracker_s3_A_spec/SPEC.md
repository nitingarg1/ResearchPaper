# tracker — In-Memory Multi-Entity Project Tracker Specification

## 1. Package Overview

`tracker` is a single-process, in-memory Python package that models a simplified project management system. It exposes a single public entry point:

```python
from tracker import Tracker
```

All state lives in Python objects within a `Tracker` instance; nothing is persisted to disk.

---

## 2. Entities and Data Models

### 2.1 User

| Field  | Type   | Notes                                |
|--------|--------|--------------------------------------|
| uid    | `int`  | Auto-incrementing unique identifier  |
| name   | `str`  | Non-empty, stripped of whitespace     |

### 2.2 Project

| Field    | Type       | Notes                                      |
|----------|------------|--------------------------------------------|
| pid      | `int`      | Auto-incrementing unique identifier         |
| name     | `str`      | Non-empty, stripped of whitespace            |
| owner_uid| `int`      | Must reference an existing User             |
| members  | `set[int]` | Set of user IDs who are members (owner is always included) |

### 2.3 Task

| Field       | Type       | Notes                                              |
|-------------|------------|----------------------------------------------------|
| tid         | `int`      | Auto-incrementing unique identifier                 |
| pid         | `int`      | Must reference an existing Project                  |
| title       | `str`      | Non-empty, stripped of whitespace                   |
| creator_uid | `int`      | Must reference an existing User who is a project member |
| assignee_uid| `int or None` | `None` initially; when set, must reference an existing User who is a project member |
| status      | `str`      | One of `'todo'`, `'in_progress'`, `'done'`; defaults to `'todo'` |
| label_ids   | `set[int]` | Set of Label IDs attached to this task              |

### 2.4 Comment

| Field    | Type   | Notes                                      |
|----------|--------|--------------------------------------------|
| cid      | `int`  | Auto-incrementing unique identifier         |
| tid      | `int`  | Must reference an existing Task             |
| uid      | `int`  | Must reference an existing User who is a project member |
| text     | `str`  | Non-empty, stripped of whitespace            |

### 2.5 Label

| Field | Type   | Notes                                          |
|-------|--------|------------------------------------------------|
| lid   | `int`  | Auto-incrementing unique identifier             |
| pid   | `int`  | Must reference an existing Project              |
| name  | `str`  | Non-empty, stripped of whitespace; unique per project |

---

## 3. Public API — `Tracker` Class

### 3.1 `create_user(name) -> int`

- **Purpose**: Register a new user.
- **Parameters**: `name` — `str`, the display name.
- **Returns**: `int` — the new user's `uid`.
- **Validation**:
  - `name` must be a non-empty string after stripping whitespace.
  - Raises `ValueError` if validation fails.
- **Side effects**: Allocates the next available `uid` (starts at 1).

### 3.2 `create_project(owner_uid, name) -> int`

- **Purpose**: Create a new project owned by the specified user.
- **Parameters**: `owner_uid` — `int`, `name` — `str`.
- **Returns**: `int` — the new project's `pid`.
- **Validation**:
  - `owner_uid` must reference an existing user; otherwise `LookupError`.
  - `name` must be a non-empty string after stripping; otherwise `ValueError`.
- **Side effects**: The owner is automatically added to the project's member set.

### 3.3 `add_member(pid, uid)`

- **Purpose**: Grant a user membership in a project.
- **Parameters**: `pid` — `int`, `uid` — `int`.
- **Returns**: `None`.
- **Validation**:
  - `pid` must reference an existing project; otherwise `LookupError`.
  - `uid` must reference an existing user; otherwise `LookupError`.
  - `uid` must not already be a member; otherwise `ValueError`.
- **Permission**: **Only the project owner** (`pid.owner_uid == uid`) may call this. The caller must be the owner themselves; raising `PermissionError` otherwise.
- **Side effects**: `uid` is added to `project.members`.

### 3.4 `create_task(pid, title, creator_uid) -> int`

- **Purpose**: Create a new task within a project.
- **Parameters**: `pid` — `int`, `title` — `str`, `creator_uid` — `int`.
- **Returns**: `int` — the new task's `tid`.
- **Validation**:
  - `pid` must reference an existing project; otherwise `LookupError`.
  - `title` must be a non-empty string after stripping; otherwise `ValueError`.
  - `creator_uid` must reference an existing user; otherwise `LookupError`.
  - `creator_uid` must be a member of project `pid`; otherwise `PermissionError`.
- **Side effects**: Task status defaults to `'todo'`; `assignee_uid` is `None`; `label_ids` is empty.

### 3.5 `assign_task(tid, uid)`

- **Purpose**: Set or change the assignee of a task.
- **Parameters**: `tid` — `int`, `uid` — `int`.
- **Returns**: `None`.
- **Validation**:
  - `tid` must reference an existing task; otherwise `LookupError`.
  - `uid` must reference an existing user; otherwise `LookupError`.
  - `uid` must be a member of the task's project; otherwise `PermissionError`.
- **Side effects**: `task.assignee_uid` is set to `uid`.

### 3.6 `set_status(tid, status)`

- **Purpose**: Transition a task to a new status.
- **Parameters**: `tid` — `int`, `status` — `str`.
- **Returns**: `None`.
- **Validation**:
  - `tid` must reference an existing task; otherwise `LookupError`.
  - `status` must be one of `'todo'`, `'in_progress'`, `'done'`; otherwise `ValueError`.
  - The transition must be legal (see §4); otherwise `ValueError` with message indicating illegal transition.
- **Side effects**: `task.status` is updated.

### 3.7 `add_comment(tid, uid, text) -> int`

- **Purpose**: Add a comment to a task.
- **Parameters**: `tid` — `int`, `uid` — `int`, `text` — `str`.
- **Returns**: `int` — the new comment's `cid`.
- **Validation**:
  - `tid` must reference an existing task; otherwise `LookupError`.
  - `uid` must reference an existing user; otherwise `LookupError`.
  - `uid` must be a member of the task's project; otherwise `PermissionError`.
  - `text` must be a non-empty string after stripping; otherwise `ValueError`.

### 3.8 `add_label(pid, name) -> int`

- **Purpose**: Create a label scoped to a project.
- **Parameters**: `pid` — `int`, `name` — `str`.
- **Returns**: `int` — the new label's `lid`.
- **Validation**:
  - `pid` must reference an existing project; otherwise `LookupError`.
  - `name` must be a non-empty string after stripping; otherwise `ValueError`.
  - A label with the same `name` must not already exist within the same project; otherwise `ValueError`.
- **Note**: No caller restriction — any caller may create labels. (Labels are scoped to a project but do not require membership to create.)

### 3.9 `attach_label(tid, lid)`

- **Purpose**: Attach a label to a task.
- **Parameters**: `tid` — `int`, `lid` — `int`.
- **Returns**: `None`.
- **Validation**:
  - `tid` must reference an existing task; otherwise `LookupError`.
  - `lid` must reference an existing label; otherwise `LookupError`.
  - The label's project (`lid.pid`) must be the same as the task's project (`tid.pid`); otherwise `ValueError`.
  - The label must not already be attached to the task; otherwise `ValueError`.
- **Side effects**: `lid` is added to `task.label_ids`.

### 3.10 `list_tasks(pid, status=None) -> list[dict]`

- **Purpose**: Retrieve tasks belonging to a project, optionally filtered by status.
- **Parameters**: `pid` — `int`, `status` — `str or None` (default `None`).
- **Returns**: `list[dict]` — each dict represents a task summary (see §5.2).
- **Validation**:
  - `pid` must reference an existing project; otherwise `LookupError`.
  - If `status` is provided, it must be one of `'todo'`, `'in_progress'`, `'done'`; otherwise `ValueError`.
- **Ordering**: Tasks are returned in ascending `tid` order.

### 3.11 `delete_project(pid)`

- **Purpose**: Permanently remove a project and all associated data.
- **Parameters**: `pid` — `int`.
- **Returns**: `None`.
- **Validation**:
  - `pid` must reference an existing project; otherwise `LookupError`.
- **Side effects** (cascade, see §6): Deletes all tasks belonging to the project, all comments on those tasks, all labels belonging to the project, and removes the project itself.

### 3.12 `task_detail(tid) -> dict`

- **Purpose**: Return a full representation of a task including assignee, status, labels, and comments.
- **Parameters**: `tid` — `int`.
- **Returns**: `dict` — see §5.1 for the complete structure.
- **Validation**:
  - `tid` must reference an existing task; otherwise `LookupError`.

---

## 4. Status Workflow and Legal Transitions

Valid statuses: `'todo'`, `'in_progress'`, `'done'`.

```
                ┌──────────────┐
                │     todo     │
                └──────┬───────┘
                       │
              todo → in_progress
                       │
                ┌──────▼───────┐
                │ in_progress  │
                └──────┬───────┘
                       │
          in_progress → done
                       │
                ┌──────▼───────┐
                │     done     │
                └──────────────┘
```

### Legal transitions (from → to)

| From         | Allowed targets          |
|--------------|--------------------------|
| `todo`       | `in_progress`            |
| `in_progress`| `done`                   |
| `done`       | *(no transitions allowed — terminal state)* |

### Rules
- A newly created task starts in `'todo'`.
- `'done'` is a terminal state; no further status changes are permitted.
- Backward transitions are not allowed (e.g., `done → todo` is illegal, `in_progress → todo` is illegal).

---

## 5. Data Returned by Query Methods

### 5.1 `task_detail(tid)` return value

```python
{
    "tid": int,
    "pid": int,
    "title": str,
    "creator_uid": int,
    "assignee_uid": int | None,
    "status": str,              # one of 'todo', 'in_progress', 'done'
    "label_ids": [int, ...],    # sorted list
    "comments": [               # sorted by cid ascending
        {
            "cid": int,
            "uid": int,
            "text": str,
        },
        ...
    ]
}
```

### 5.2 `list_tasks(pid)` return value (per item)

```python
{
    "tid": int,
    "title": str,
    "creator_uid": int,
    "assignee_uid": int | None,
    "status": str,
}
```

---

## 6. Cascade-Delete Behavior

When `delete_project(pid)` is called:

1. **Comments**: All comments whose `tid` references a task in project `pid` are deleted.
2. **Tasks**: All tasks whose `pid` references project `pid` are deleted.
3. **Labels**: All labels whose `pid` references project `pid` are deleted.
4. **Project**: The project record itself is deleted.

Order of deletion: comments first (since they reference tasks), then tasks, then labels, then the project. This ensures referential integrity is maintained at every step.

After deletion, any `tid`, `cid`, or `lid` that was previously valid will cause `LookupError` on subsequent calls.

---

## 7. Validation and Referential-Integrity Rules

### 7.1 Identifier validation
- All entity IDs (`uid`, `pid`, `tid`, `cid`, `lid`) are positive integers assigned sequentially starting at 1.
- Any method receiving an ID that does not correspond to an existing entity raises `LookupError`.

### 7.2 Name/text validation
- All name and text fields must be non-empty strings after calling `.strip()`. Whitespace-only strings are rejected.
- Failed validation raises `ValueError`.

### 7.3 Referential integrity
- A Task's `pid` must reference an existing Project.
- A Task's `creator_uid` must reference an existing User.
- A Task's `assignee_uid` (when not `None`) must reference an existing User.
- A Comment's `tid` must reference an existing Task.
- A Comment's `uid` must reference an existing User.
- A Label's `pid` must reference an existing Project.
- An `attach_label` call requires that the label and task belong to the same project.

### 7.4 Uniqueness constraints
- Label names are unique within a project: `add_label(pid, name)` raises `ValueError` if a label with that name already exists in project `pid`.
- A label may only be attached to a task once; duplicate `attach_label(tid, lid)` calls raise `ValueError`.

### 7.5 Duplicate membership
- `add_member(pid, uid)` raises `ValueError` if `uid` is already a member of project `pid`.

---

## 8. Permission Rules Summary

| Operation        | Caller / Constraint                                                                 |
|------------------|-------------------------------------------------------------------------------------|
| `add_member`     | **Only** the project owner may add members. Raises `PermissionError` otherwise.     |
| `create_task`    | The `creator_uid` must be a project member. Raises `PermissionError` otherwise.     |
| `assign_task`    | The `uid` must be a project member. Raises `PermissionError` otherwise.             |
| `add_comment`    | The `uid` must be a project member. Raises `PermissionError` otherwise.             |
| All other ops    | No caller/permission constraint beyond referential integrity and validation.        |

---

## 9. Exception Types

| Exception       | When raised                                                      |
|-----------------|------------------------------------------------------------------|
| `ValueError`    | Invalid input (empty name, bad status, illegal transition, duplicate label name, duplicate attach, duplicate membership) |
| `LookupError`   | Referenced entity does not exist                                 |
| `PermissionError`| Caller or referenced user lacks required membership/ownership   |

All exceptions inherit from Python's built-in exception hierarchy.

---

## 10. Internal Design Constraints

- All state is held in-memory within a `Tracker` instance.
- Auto-increment counters for IDs are scoped per `Tracker` instance.
- Module structure (suggested): one module per entity for model + validation + storage, plus a `Tracker` facade class that orchestrates calls.
- The package is importable as `from tracker import Tracker`; the `Tracker` class must be the sole public entry point.

---

## 11. Edge Cases and Implicit Behaviors

- Deleting a project does not affect Users in any way.
- A user with no projects or tasks can still exist.
- An unassigned task (`assignee_uid is None`) is valid and can be listed or detailed.
- Attaching the same label to multiple tasks within the same project is allowed.
- `list_tasks` with `status=None` returns all tasks for the project regardless of status.
- All string comparisons for names/statuses are case-sensitive and exact.
