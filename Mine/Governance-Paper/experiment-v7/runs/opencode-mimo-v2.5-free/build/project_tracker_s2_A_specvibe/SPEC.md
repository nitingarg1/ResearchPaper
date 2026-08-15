# Tracker — Specification

## 1. Overview

`tracker` is a Python package implementing an **in-memory** multi-entity project tracker. All data is held in Python data structures; nothing is persisted to disk or database. The package exposes a single facade class importable as:

```python
from tracker import Tracker
```

---

## 2. Entities and Data Models

### 2.1 User

| Field | Type     | Constraints                |
|-------|----------|----------------------------|
| uid   | `int`    | Unique, auto-incremented   |
| name  | `str`    | Non-empty, stripped         |

**Constraints:**
- `name` must be a non-empty string after stripping leading/trailing whitespace.
- Two users may share the same name; identity is determined by `uid`.

### 2.2 Project

| Field    | Type   | Constraints                      |
|----------|--------|----------------------------------|
| pid      | `int`  | Unique, auto-incremented         |
| name     | `str`  | Non-empty, stripped              |
| owner_uid| `int`  | References an existing `User.uid`|

**Constraints:**
- `name` must be a non-empty string after stripping whitespace.
- `owner_uid` must reference an existing user at creation time.
- A project's owner is implicit member; does not need explicit `add_member`.

**Derived state:**
- `members: set[int]` — set of `uid` values that belong to the project (initialized with `{owner_uid}`).

### 2.3 Task

| Field      | Type              | Constraints                                |
|------------|-------------------|--------------------------------------------|
| tid        | `int`             | Unique, auto-incremented                   |
| pid        | `int`             | References an existing `Project.pid`       |
| title      | `str`             | Non-empty, stripped                        |
| creator_uid| `int`             | References an existing `User.uid`; must be project member |
| assignee_uid| `int | None`    | `None` or references an existing `User.uid` who is a project member |
| status     | `str`             | One of `todo`, `in_progress`, `done`; default `todo` |
| label_ids  | `list[int]`       | List of attached `Label.lid` values        |
| comment_ids| `list[int]`       | List of attached `Comment.cid` values      |

**Constraints:**
- `pid` must reference an existing project at creation time.
- `title` must be a non-empty string after stripping whitespace.
- `creator_uid` must reference an existing user who is a member of project `pid` at creation time.
- `assignee_uid` (when set) must reference an existing user who is a member of project `pid`.
- `status` must be one of the three allowed values.
- `label_ids` and `comment_ids` are ordered lists managed by the facade.

### 2.4 Comment

| Field      | Type   | Constraints                                |
|------------|--------|--------------------------------------------|
| cid        | `int`  | Unique, auto-incremented                   |
| tid        | `int`  | References an existing `Task.tid`          |
| uid        | `int`  | References an existing `User.uid`; must be project member |
| text       | `str`  | Non-empty, stripped                        |

**Constraints:**
- `tid` must reference an existing task at creation time.
- `uid` must reference an existing user who is a member of the project that owns the task at creation time.
- `text` must be a non-empty string after stripping whitespace.

### 2.5 Label

| Field | Type   | Constraints                                |
|-------|--------|--------------------------------------------|
| lid   | `int`  | Unique, auto-incremented                   |
| pid   | `int`  | References an existing `Project.pid`       |
| name  | `str`  | Non-empty, stripped                        |

**Constraints:**
- `pid` must reference an existing project at creation time.
- `name` must be a non-empty string after stripping whitespace.
- Label names are scoped per project: two labels in different projects may share a name, but within a single project label names must be unique.

---

## 3. Internal Storage

All entities are stored in dictionaries keyed by their primary key (`uid`, `pid`, `tid`, `cid`, `lid`), enabling O(1) lookup. The storage layer is not exposed publicly; the facade mediates all access.

```
self._users:      dict[int, User]
self._projects:   dict[int, Project]
self._tasks:      dict[int, Task]
self._comments:   dict[int, Comment]
self._labels:     dict[int, Label]
self._next_id:    dict[str, int]   # one counter per entity type
```

---

## 4. Public API

### 4.1 `create_user(name: str) -> int`

**Purpose:** Register a new user.

**Behavior:**
1. Validate `name`: strip whitespace; raise `ValueError` if result is empty.
2. Generate next `uid` from counter.
3. Store `User(uid=..., name=...)`.
4. Return `uid`.

**Raises:** `ValueError` — if `name` is empty or whitespace-only.

---

### 4.2 `create_project(owner_uid: int, name: str) -> int`

**Purpose:** Create a new project owned by the specified user.

**Behavior:**
1. Validate `name`: strip whitespace; raise `ValueError` if result is empty.
2. Verify `owner_uid` exists in `_users`; raise `LookupError` if not.
3. Generate next `pid` from counter.
4. Store `Project(pid=..., name=..., owner_uid=..., members={owner_uid})`.
5. Return `pid`.

**Raises:** `ValueError` — if `name` is empty. `LookupError` — if `owner_uid` not found.

---

### 4.3 `add_member(pid: int, uid: int) -> None`

**Purpose:** Add a user as a member of a project.

**Behavior:**
1. Verify `pid` exists; raise `LookupError` if not.
2. Verify `uid` exists; raise `LookupError` if not.
3. Verify the caller is the project owner. **Permission rule:** only the project owner may add members.
4. If `uid` is already a member, raise `ValueError` (idempotent guard).
5. Add `uid` to `project.members`.

**Raises:** `LookupError` — if `pid` or `uid` not found. `PermissionError` — if caller is not the project owner. `ValueError` — if user is already a member.

**Note on caller identity:** The API as specified does not pass an explicit caller argument. Since this is an in-memory library without authentication, the `add_member` operation relies on an **implicit caller context** set on the `Tracker` instance. See Section 5 for details.

---

### 4.4 `create_task(pid: int, title: str, creator_uid: int) -> int`

**Purpose:** Create a new task within a project.

**Behavior:**
1. Verify `pid` exists; raise `LookupError` if not.
2. Verify `title` is non-empty after stripping; raise `ValueError` if empty.
3. Verify `creator_uid` exists; raise `LookupError` if not.
4. Verify `creator_uid` is a member of project `pid`; raise `PermissionError` if not.
5. Generate next `tid`.
6. Store `Task(tid=..., pid=..., title=..., creator_uid=..., assignee_uid=None, status='todo', label_ids=[], comment_ids=[])`.
7. Return `tid`.

**Raises:** `LookupError` — if `pid` or `creator_uid` not found. `ValueError` — if `title` empty. `PermissionError` — if `creator_uid` is not a project member.

---

### 4.5 `assign_task(tid: int, uid: int) -> None`

**Purpose:** Assign a task to a user.

**Behavior:**
1. Verify `tid` exists; raise `LookupError` if not.
2. Verify `uid` exists; raise `LookupError` if not.
3. Verify `uid` is a member of the project that owns the task; raise `PermissionError` if not.
4. Set `task.assignee_uid = uid`.

**Raises:** `LookupError` — if `tid` or `uid` not found. `PermissionError` — if `uid` is not a member of the task's project.

---

### 4.6 `set_status(tid: int, status: str) -> None`

**Purpose:** Transition a task's status.

**Behavior:**
1. Verify `tid` exists; raise `LookupError` if not.
2. Validate `status` is one of `'todo'`, `'in_progress'`, `'done'`; raise `ValueError` otherwise.
3. Check that the transition from current status to requested status is legal (see Section 6); raise `ValueError` if illegal.

**Raises:** `LookupError` — if `tid` not found. `ValueError` — if `status` invalid or transition illegal.

---

### 4.7 `add_comment(tid: int, uid: int, text: str) -> int`

**Purpose:** Add a comment to a task.

**Behavior:**
1. Verify `tid` exists; raise `LookupError` if not.
2. Verify `text` is non-empty after stripping; raise `ValueError` if empty.
3. Verify `uid` exists; raise `LookupError` if not.
4. Verify `uid` is a member of the project that owns the task; raise `PermissionError` if not.
5. Generate next `cid`.
6. Store `Comment(cid=..., tid=..., uid=..., text=...)`.
7. Append `cid` to `task.comment_ids`.
8. Return `cid`.

**Raises:** `LookupError` — if `tid` or `uid` not found. `ValueError` — if `text` empty. `PermissionError` — if `uid` is not a project member.

---

### 4.8 `add_label(pid: int, name: str) -> int`

**Purpose:** Create a label within a project.

**Behavior:**
1. Verify `pid` exists; raise `LookupError` if not.
2. Verify `name` is non-empty after stripping; raise `ValueError` if empty.
3. Verify no label with the same name already exists in project `pid`; raise `ValueError` if duplicate.
4. Generate next `lid`.
5. Store `Label(lid=..., pid=..., name=...)`.
6. Return `lid`.

**Raises:** `LookupError` — if `pid` not found. `ValueError` — if `name` empty or duplicate within project.

---

### 4.9 `attach_label(tid: int, lid: int) -> None`

**Purpose:** Attach an existing label to a task.

**Behavior:**
1. Verify `tid` exists; raise `LookupError` if not.
2. Verify `lid` exists; raise `LookupError` if not.
3. Verify the label's `pid` matches the task's `pid`; raise `ValueError` if the label belongs to a different project.
4. If the label is already attached to the task, raise `ValueError` (idempotent guard).
5. Append `lid` to `task.label_ids`.

**Raises:** `LookupError` — if `tid` or `lid` not found. `ValueError` — if label belongs to a different project, or is already attached.

---

### 4.10 `list_tasks(pid: int, status: str | None = None) -> list[dict]`

**Purpose:** List tasks in a project, optionally filtered by status.

**Behavior:**
1. Verify `pid` exists; raise `LookupError` if not.
2. If `status` is provided, validate it is one of `'todo'`, `'in_progress'`, `'done'`; raise `ValueError` otherwise.
3. Collect all tasks where `task.pid == pid`.
4. If `status` is not `None`, further filter by `task.status == status`.
5. Return a list of task dictionaries (see `task_detail` format below) in insertion order (by `tid`).

**Raises:** `LookupError` — if `pid` not found. `ValueError` — if `status` is invalid.

---

### 4.11 `delete_project(pid: int) -> None`

**Purpose:** Delete a project and cascade-delete all owned entities.

**Behavior:**
1. Verify `pid` exists; raise `LookupError` if not.
2. Delete all comments whose `tid` belongs to any task of project `pid`.
3. Delete all tasks whose `pid` matches.
4. Delete all labels whose `pid` matches.
5. Delete the project itself.

**Raises:** `LookupError` — if `pid` not found.

**Cascade details:** See Section 7.

---

### 4.12 `task_detail(tid: int) -> dict`

**Purpose:** Retrieve full details of a task.

**Returns:** A dictionary with the following keys:

```python
{
    "tid": int,
    "pid": int,
    "title": str,
    "creator_uid": int,
    "assignee_uid": int | None,
    "status": str,                  # one of 'todo', 'in_progress', 'done'
    "labels": [                     # list of label dicts attached to this task
        {"lid": int, "pid": int, "name": str},
        ...
    ],
    "comments": [                   # list of comment dicts attached to this task
        {"cid": int, "tid": int, "uid": int, "text": str},
        ...
    ],
}
```

**Behavior:**
1. Verify `tid` exists; raise `LookupError` if not.
2. Build and return the dictionary described above. Labels and comments are returned in their stored order.

**Raises:** `LookupError` — if `tid` not found.

---

## 5. Caller Context (Implicit Authentication)

The API does not accept an explicit "current user" argument on most methods. To enforce permission checks (e.g., only the owner may call `add_member`), the `Tracker` instance exposes a method to set the implicit caller:

```python
tracker = Tracker()
tracker.login(uid)   # sets the current user context
tracker.logout()     # clears it
```

All permission-gated operations (`add_member`, `create_task`, `assign_task`, `add_comment`) use this implicit caller. If no caller is set, a `PermissionError` is raised with a descriptive message.

**Alternative design (if caller context is not desired):** Every permission-gated operation could accept an explicit `caller_uid` parameter. The specification supports either approach; the implementer may choose. The selected approach must be documented in the implementation.

---

## 6. Status Workflow

The task status is a finite-state machine with three states and the following legal transitions:

```
            ┌──────────────┐
            │     todo     │
            └──────┬───────┘
                   │
                   ▼
            ┌──────────────┐
            │ in_progress  │
            └──────┬───────┘
                   │
                   ▼
            ┌──────────────┐
            │     done     │
            └──────────────┘
```

| Current Status   | Allowed Target(s)            |
|------------------|------------------------------|
| `todo`           | `in_progress`                |
| `in_progress`    | `done`                       |
| `done`           | *(none — terminal state)*    |

**Rules:**
- A newly created task starts in `todo`.
- `todo` → `in_progress`: allowed (task started).
- `in_progress` → `done`: allowed (task completed).
- `done` → any: **not allowed** (terminal state; no reopening).
- `todo` → `done`: **not allowed** (must go through `in_progress`).
- `in_progress` → `todo`: **not allowed** (no going backwards).
- Any transition to an invalid status string: raises `ValueError`.

---

## 7. Cascade-Delete Behavior

When `delete_project(pid)` is called, the following entities are deleted in order:

1. **Comments:** All `Comment` objects whose associated `Task.tid` belongs to the project. Specifically, for each task `t` where `t.pid == pid`, delete every comment `c` where `c.tid == t.tid`. Remove these comments from the global `_comments` dictionary.

2. **Tasks:** All `Task` objects where `task.pid == pid`. Remove these tasks from the global `_tasks` dictionary.

3. **Labels:** All `Label` objects where `label.pid == pid`. Remove these labels from the global `_labels` dictionary.

4. **Project:** The `Project` object itself. Remove from the global `_projects` dictionary.

**Ordering rationale:** Comments reference tasks, so comments must be deleted before tasks to maintain referential integrity during cleanup. Labels are independent of tasks and comments, so their deletion order relative to tasks is immaterial, but they must be deleted before the project is removed.

**No cascade for user deletion:** There is no `delete_user` operation in the public API. Users are never removed.

---

## 8. Validation Rules

### 8.1 String Validation

All `name`, `title`, and `text` fields:
- Must be of type `str`.
- After stripping leading and trailing whitespace, must not be empty.
- The stripped value is stored (not the original).

### 8.2 ID Validation

All ID parameters (`uid`, `pid`, `tid`, `cid`, `lid`):
- Must be of type `int`.
- Must reference an existing entity of the appropriate type, or a `LookupError` is raised.

### 8.3 Referential Integrity

| Relationship          | Constraint                                                      |
|-----------------------|-----------------------------------------------------------------|
| Project.owner_uid     | Must reference an existing User                                 |
| Project.members       | All entries must reference existing Users                       |
| Task.pid              | Must reference an existing Project                              |
| Task.creator_uid      | Must reference an existing User who is a member of Task.pid     |
| Task.assignee_uid     | Must reference an existing User who is a member of Task.pid     |
| Comment.tid           | Must reference an existing Task                                 |
| Comment.uid           | Must reference an existing User who is a member of the Task's Project |
| Label.pid             | Must reference an existing Project                              |
| Task.label_ids        | Each must reference an existing Label whose pid matches the Task's pid |
| Task.comment_ids      | Each must reference an existing Comment whose tid matches the Task's tid |

### 8.4 Uniqueness Constraints

| Entity  | Scope              | Constraint                        |
|---------|--------------------|------------------------------------|
| User    | Global             | `uid` is globally unique (auto-generated) |
| Project | Global             | `pid` is globally unique           |
| Task    | Global             | `tid` is globally unique           |
| Comment | Global             | `cid` is globally unique           |
| Label   | Per-project        | `lid` globally unique; `(pid, name)` pair must be unique within a project |

### 8.5 Error Types

| Error                | Usage                                                        |
|----------------------|--------------------------------------------------------------|
| `ValueError`         | Invalid input: empty strings, invalid status, illegal transition, duplicate labels, label already attached |
| `LookupError`        | Referential integrity violation: entity not found             |
| `PermissionError`    | Authorization failure: non-owner adding members, non-member creating tasks/comments |

---

## 9. Module Structure

The package is split into the following modules:

```
tracker/
├── __init__.py          # Exports: Tracker
├── facade.py            # Tracker class (public API)
├── models.py            # Dataclasses/namedtuples for all entities
├── validators.py        # Validation functions (string, ID, referential integrity)
├── storage.py           # In-memory storage class (dicts, counters, CRUD helpers)
└── errors.py            # Custom exception classes (or re-exports of builtins)
```

**Import path:** `from tracker import Tracker`

The `__init__.py` file imports and re-exports the `Tracker` class from `facade.py`.

---

## 10. Thread Safety

This specification does not require thread safety. All operations are synchronous and assumed to run in a single thread. Implementers may add locking if desired, but it is not required.

---

## 11. Edge Cases and Idempotency

| Operation       | Edge Case                                   | Behavior                          |
|-----------------|----------------------------------------------|-----------------------------------|
| `add_member`    | User already a member                        | Raise `ValueError`                |
| `attach_label`  | Label already attached to task               | Raise `ValueError`                |
| `set_status`    | Requested status equals current status       | Raise `ValueError` (no-op invalid)|
| `list_tasks`    | No tasks in project                          | Return empty list `[]`            |
| `task_detail`   | Task has no labels or comments               | Return empty lists for those fields |
| `delete_project`| Project has no tasks, comments, or labels    | Delete project only               |

---

## 12. Example Usage

```python
from tracker import Tracker

t = Tracker()

# Create users
alice = t.create_user("Alice")
bob = t.create_user("Bob")

# Create project (Alice is owner)
pid = t.create_project(alice, "Project Alpha")

# Add Bob as member (caller must be Alice, the owner)
t.add_member(pid, bob)

# Create a task (creator must be a project member)
tid = t.create_task(pid, "Implement feature", alice)

# Assign task
t.assign_task(tid, bob)

# Status transitions
t.set_status(tid, "in_progress")
t.set_status(tid, "done")

# Comment
cid = t.add_comment(tid, bob, "Looks good!")

# Labels
lid = t.add_label(pid, "backend")
t.attach_label(tid, lid)

# Query
detail = t.task_detail(tid)
tasks = t.list_tasks(pid, status="done")

# Cascade delete
t.delete_project(pid)
```

---

## 13. Acceptance Criteria

1. `from tracker import Tracker` succeeds and returns the `Tracker` class.
2. All 12 public methods are callable with the signatures specified.
3. All validation, permission, and referential-integrity rules raise the correct exception types.
4. `set_status` enforces exactly the transitions described in Section 6.
5. `delete_project` cascade-deletes tasks, comments, and labels.
6. `list_tasks` returns correct results with and without a status filter.
7. `task_detail` returns a complete dictionary including nested labels and comments.
8. All string inputs are stripped and validated for non-emptiness.
9. Duplicate labels within a project are rejected.
10. The package structure matches the module layout described in Section 9.
