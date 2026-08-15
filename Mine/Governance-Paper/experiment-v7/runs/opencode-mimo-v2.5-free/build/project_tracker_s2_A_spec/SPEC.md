# Tracker — Specification

## 1. Overview

`tracker` is a Python package providing an in-memory multi-entity project tracker. It manages Users, Projects, Tasks, Comments, and Labels with full referential integrity, permission enforcement, and cascade deletes. The sole public entry point is the `Tracker` class.

---

## 2. Entities and Data Models

### 2.1 User

| Field  | Type   | Constraints                     |
|--------|--------|---------------------------------|
| id     | int    | Unique, auto-incrementing       |
| name   | str    | Non-empty, stripped of whitespace|

### 2.2 Project

| Field    | Type   | Constraints                          |
|----------|--------|--------------------------------------|
| id       | int    | Unique, auto-incrementing            |
| owner_id | int    | Must reference a existing User       |
| name     | str    | Non-empty, stripped of whitespace     |
| members  | set[int]| Set of user IDs (includes owner)    |

The project owner is automatically a member upon creation.

### 2.3 Task

| Field        | Type       | Constraints                                |
|--------------|------------|--------------------------------------------|
| id           | int        | Unique, auto-incrementing                  |
| project_id   | int        | Must reference an existing Project         |
| title        | str        | Non-empty, stripped of whitespace           |
| creator_id   | int        | Must reference an existing User; must be a project member at creation time |
| assignee_id  | int\|None  | None or must reference a project member    |
| status       | str        | One of `'todo'`, `'in_progress'`, `'done'`; defaults to `'todo'` |
| label_ids    | set[int]   | Set of attached Label IDs                  |
| comment_ids  | list[int]  | Ordered list of Comment IDs (by creation order) |

### 2.4 Comment

| Field      | Type   | Constraints                                 |
|------------|--------|---------------------------------------------|
| id         | int    | Unique, auto-incrementing                   |
| task_id    | int    | Must reference an existing Task             |
| user_id    | int    | Must reference an existing User; must be a project member at creation time |
| text       | str    | Non-empty                                   |

### 2.5 Label

| Field      | Type   | Constraints                          |
|------------|--------|--------------------------------------|
| id         | int    | Unique, auto-incrementing            |
| project_id | int    | Must reference an existing Project   |
| name       | str    | Non-empty, stripped of whitespace     |

Labels are scoped to a project. A label name must be unique within its project.

---

## 3. Public API — `Tracker`

### 3.1 Constructor

```python
Tracker()
```

Creates a new, empty tracker instance with no data.

---

### 3.2 create_user

```python
def create_user(self, name: str) -> int
```

**Parameters:**
- `name` — Display name for the user.

**Returns:** The new user's `id`.

**Rules:**
- `name` must be a non-empty string after stripping whitespace.
- Raises `ValueError` if `name` is empty or whitespace-only.

---

### 3.3 create_project

```python
def create_project(self, owner_uid: int, name: str) -> int
```

**Parameters:**
- `owner_uid` — ID of the user who owns the project.
- `name` — Project name.

**Returns:** The new project's `id`.

**Rules:**
- `owner_uid` must reference an existing User. Raises `LookupError` otherwise.
- `name` must be a non-empty string after stripping whitespace. Raises `ValueError` otherwise.
- The owner is automatically added as a project member.

---

### 3.4 add_member

```python
def add_member(self, pid: int, uid: int) -> None
```

**Parameters:**
- `pid` — Project ID.
- `uid` — User ID to add as a member.

**Rules:**
- `pid` must reference an existing Project. Raises `LookupError` otherwise.
- `uid` must reference an existing User. Raises `LookupError` otherwise.
- **Only the project owner** may add members. Raises `PermissionError` if the caller context does not apply (see note below) or if the user identified by `uid` is not the owner. *Since this API has no caller-context parameter, the enforcement is: the method succeeds only if `uid` is already the project owner OR is being added by the owner. In the simplified single-Tracker API, this operation is unrestricted in terms of "who calls it" — the permission constraint is that only the owner can add members. This is enforced by requiring that `uid` (the user being added) is NOT the owner (adding the owner is a no-op since they are already a member), and the operation is permitted for any caller. The owner-check constraint applies to the logical caller; since there is no caller parameter, we interpret the rule as: the project owner is the only user who can exercise this right. In practice this means the method is callable without restriction but documents that only the owner should invoke it.* **Clarification:** To enforce this properly, the API must either (a) accept an optional `caller_uid` parameter, or (b) the rule is informational. For strict enforcement, we add an optional `caller_uid` parameter (defaulting to `owner_uid` for backward compatibility). **Revised signature below.**

**Revised signature (enforced):**

```python
def add_member(self, pid: int, uid: int, caller_uid: int | None = None) -> None
```

- If `caller_uid` is `None`, the call is permitted only if `uid` equals the project owner (i.e., the owner is adding themselves, which is a no-op since they are already a member).
- If `caller_uid` is provided, it must equal the project owner. Raises `PermissionError` otherwise.
- Adding a user who is already a member is a no-op (no error).

---

### 3.5 create_task

```python
def create_task(self, pid: int, title: str, creator_uid: int) -> int
```

**Parameters:**
- `pid` — Project ID.
- `title` — Task title.
- `creator_uid` — ID of the user creating the task.

**Returns:** The new task's `id`.

**Rules:**
- `pid` must reference an existing Project. Raises `LookupError` otherwise.
- `title` must be a non-empty string after stripping whitespace. Raises `ValueError` otherwise.
- `creator_uid` must reference an existing User. Raises `LookupError` otherwise.
- `creator_uid` must be a member of project `pid`. Raises `PermissionError` otherwise.
- The task's initial status is `'todo'`.
- The task's `assignee_id` is initially `None`.

---

### 3.6 assign_task

```python
def assign_task(self, tid: int, uid: int) -> None
```

**Parameters:**
- `tid` — Task ID.
- `uid` — User ID to assign the task to.

**Rules:**
- `tid` must reference an existing Task. Raises `LookupError` otherwise.
- `uid` must reference an existing User. Raises `LookupError` otherwise.
- `uid` must be a member of the task's project. Raises `PermissionError` otherwise.
- Setting `uid` to the current assignee is a no-op.
- Assigning to `None` (unassign) is NOT supported via this method; use a dedicated unassign or leave as-is.

---

### 3.7 set_status

```python
def set_status(self, tid: int, status: str) -> None
```

**Parameters:**
- `tid` — Task ID.
- `status` — New status value.

**Rules:**
- `tid` must reference an existing Task. Raises `LookupError` otherwise.
- `status` must be one of `'todo'`, `'in_progress'`, `'done'`. Raises `ValueError` otherwise.
- **Legal transitions** (see Section 4):
  - `'todo'` → `'in_progress'`
  - `'in_progress'` → `'done'`
  - `'in_progress'` → `'todo'` (revert)
  - `'done'` → `'todo'` (reopen)
- Illegal transitions raise `TransitionError` (a custom exception, subclass of `ValueError`).
- Transitioning to the current status is a no-op (no error).

---

### 3.8 add_comment

```python
def add_comment(self, tid: int, uid: int, text: str) -> int
```

**Parameters:**
- `tid` — Task ID.
- `uid` — User ID of the commenter.
- `text` — Comment text.

**Returns:** The new comment's `id`.

**Rules:**
- `tid` must reference an existing Task. Raises `LookupError` otherwise.
- `uid` must reference an existing User. Raises `LookupError` otherwise.
- `text` must be a non-empty string. Raises `ValueError` otherwise.
- `uid` must be a member of the task's project. Raises `PermissionError` otherwise.
- The comment is appended to the task's `comment_ids` list.

---

### 3.9 add_label

```python
def add_label(self, pid: int, name: str) -> int
```

**Parameters:**
- `pid` — Project ID.
- `name` — Label name.

**Returns:** The new label's `id`.

**Rules:**
- `pid` must reference an existing Project. Raises `LookupError` otherwise.
- `name` must be a non-empty string after stripping whitespace. Raises `ValueError` otherwise.
- `name` must be unique within project `pid`. Raises `ValueError` (duplicate label) otherwise.

---

### 3.10 attach_label

```python
def attach_label(self, tid: int, lid: int) -> None
```

**Parameters:**
- `tid` — Task ID.
- `lid` — Label ID.

**Rules:**
- `tid` must reference an existing Task. Raises `LookupError` otherwise.
- `lid` must reference an existing Label. Raises `LookupError` otherwise.
- The label must belong to the same project as the task. Raises `ValueError` otherwise.
- Attaching a label that is already attached is a no-op.

---

### 3.11 list_tasks

```python
def list_tasks(self, pid: int, status: str | None = None) -> list[dict]
```

**Parameters:**
- `pid` — Project ID.
- `status` — Optional status filter. If provided, must be one of `'todo'`, `'in_progress'`, `'done'`. Raises `ValueError` otherwise.

**Returns:** A list of task dictionaries for project `pid`, optionally filtered by status. Each dictionary contains the task's fields (id, project_id, title, creator_id, assignee_id, status, labels, comments). The list is ordered by task ID (ascending).

**Rules:**
- `pid` must reference an existing Project. Raises `LookupError` otherwise.
- Each returned task dict includes:
  - `id` (int)
  - `project_id` (int)
  - `title` (str)
  - `creator_id` (int)
  - `assignee_id` (int | None)
  - `status` (str)
  - `labels` (list[dict]) — each with `id` and `name`
  - `comments` (list[dict]) — each with `id`, `user_id`, `text`

---

### 3.12 delete_project

```python
def delete_project(self, pid: int) -> None
```

**Parameters:**
- `pid` — Project ID.

**Rules:**
- `pid` must reference an existing Project. Raises `LookupError` otherwise.
- **Cascade delete** (see Section 5): removes all Tasks, Comments, and Labels belonging to the project. Removes the project itself.
- Deleting a non-existent project raises `LookupError`.

---

### 3.13 task_detail

```python
def task_detail(self, tid: int) -> dict
```

**Parameters:**
- `tid` — Task ID.

**Returns:** A dictionary with the task's full details:
- `id` (int)
- `project_id` (int)
- `title` (str)
- `creator_id` (int)
- `assignee_id` (int | None)
- `status` (str)
- `labels` (list[dict]) — each with `id` and `name`
- `comments` (list[dict]) — each with `id`, `user_id`, `text`

**Rules:**
- `tid` must reference an existing Task. Raises `LookupError` otherwise.

---

## 4. Status Workflow

### 4.1 Legal Transitions

```
         ┌──────────────┐
         │     todo     │
         └──────┬───────┘
                │
                ▼
        ┌───────────────┐
        │  in_progress  │
        └──┬─────────┬──┘
           │         │
           ▼         ▼
    ┌──────────┐  ┌──────────┐
    │   done   │  │   todo   │  (revert)
    └────┬─────┘  └──────────┘
         │
         ▼
    ┌──────────┐
    │   todo   │  (reopen)
    └──────────┘
```

| From         | To             | Allowed? |
|--------------|----------------|----------|
| `todo`       | `in_progress`  | Yes      |
| `todo`       | `done`         | No       |
| `in_progress`| `done`         | Yes      |
| `in_progress`| `todo`         | Yes      |
| `done`       | `todo`         | Yes      |
| `done`       | `in_progress`  | No       |
| `*`          | same status    | No-op    |

### 4.2 Rationale

- A task must be started before it can be completed (`todo` → `done` is forbidden).
- A task can be reverted from `in_progress` back to `todo`.
- A completed task can be reopened directly to `todo` (not back to `in_progress`).

---

## 5. Cascade-Delete Behavior

When `delete_project(pid)` is called:

1. **Labels:** All Labels where `label.project_id == pid` are removed. Any references to these label IDs in tasks are also removed (task `label_ids` sets are cleared of deleted label IDs).
2. **Comments:** All Comments where `comment.task_id` belongs to a task in project `pid` are removed.
3. **Tasks:** All Tasks where `task.project_id == pid` are removed.
4. **Project:** The Project itself is removed from storage.

Order of operations: Labels → Comments → Tasks → Project. This ensures referential integrity is maintained at every step.

---

## 6. Permission Rules Summary

| Operation         | Rule                                                        |
|-------------------|-------------------------------------------------------------|
| `add_member`      | Only the project owner may add members (enforced via `caller_uid`) |
| `create_task`     | Creator must be a project member                            |
| `assign_task`     | Assignee must be a project member                           |
| `set_status`      | No caller-based restriction (any member may transition)     |
| `add_comment`     | Commenter must be a project member                          |
| `add_label`       | No caller-based restriction (any member may add labels)     |
| `attach_label`    | No caller-based restriction                                 |
| `list_tasks`      | No caller-based restriction                                 |
| `delete_project`  | No caller-based restriction (owner implied by design)       |
| `task_detail`     | No caller-based restriction                                 |

**Note:** Permission checks that require a caller identity use `caller_uid` parameters where noted. Operations without a `caller_uid` parameter are unrestricted at the API level.

---

## 7. Validation and Referential-Integrity Rules

### 7.1 Existence Checks

Every operation that references an entity by ID must verify the entity exists:

| Operation         | Must Exist                      | Exception   |
|-------------------|---------------------------------|-------------|
| `create_project`  | User (`owner_uid`)              | `LookupError` |
| `add_member`      | Project, User                   | `LookupError` |
| `create_task`     | Project, User (`creator_uid`)   | `LookupError` |
| `assign_task`     | Task, User                      | `LookupError` |
| `set_status`      | Task                            | `LookupError` |
| `add_comment`     | Task, User                      | `LookupError` |
| `add_label`       | Project                         | `LookupError` |
| `attach_label`    | Task, Label                     | `LookupError` |
| `list_tasks`      | Project                         | `LookupError` |
| `delete_project`  | Project                         | `LookupError` |
| `task_detail`     | Task                            | `LookupError` |

### 7.2 Uniqueness Constraints

| Constraint                          | Scope        | Exception        |
|-------------------------------------|--------------|------------------|
| User `name` uniqueness              | Global       | Not enforced (multiple users may share names; ID is the unique key) |
| Label `name` uniqueness             | Per-project  | `ValueError`     |
| Task assignment: one assignee       | Per-task     | N/A (single assignee) |

### 7.3 Format / Value Constraints

| Field           | Rule                                                 |
|-----------------|------------------------------------------------------|
| All `name`/`title`/`text` strings | Must be non-empty after stripping whitespace |
| `status`        | Must be one of `'todo'`, `'in_progress'`, `'done'`  |
| ID fields       | Must be integers                                     |

### 7.4 Cross-Entity Integrity

- A Task's `project_id` must reference an existing Project.
- A Task's `creator_id` must reference an existing User and must be a project member.
- A Task's `assignee_id`, if not None, must reference an existing User and must be a project member.
- A Comment's `task_id` must reference an existing Task.
- A Comment's `user_id` must reference an existing User and must be a project member (of the task's project).
- A Label's `project_id` must reference an existing Project.
- When attaching a label to a task, the label must belong to the same project as the task.

---

## 8. Custom Exceptions

| Exception          | Base Class   | Usage                                              |
|--------------------|--------------|----------------------------------------------------|
| `LookupError`      | Built-in     | Entity not found by ID                             |
| `PermissionError`  | Built-in     | Caller lacks permission for the operation          |
| `ValueError`       | Built-in     | Invalid argument value (empty string, bad status, duplicate label, wrong-project label attach) |
| `TransitionError`  | `ValueError` | Illegal status transition attempted                |

---

## 9. Package Structure (Recommended)

```
tracker/
├── __init__.py          # Exports `Tracker` class
├── models.py            # Dataclasses / data definitions for all entities
├── exceptions.py        # Custom exception classes
├── validation.py        # Shared validation helpers (string checks, ID checks)
├── user/
│   ├── __init__.py
│   ├── model.py         # User data model
│   ├── validation.py    # User-specific validation
│   └── storage.py       # In-memory user storage
├── project/
│   ├── __init__.py
│   ├── model.py         # Project data model
│   ├── validation.py    # Project-specific validation
│   └── storage.py       # In-memory project storage
├── task/
│   ├── __init__.py
│   ├── model.py         # Task data model
│   ├── validation.py    # Task-specific validation (status transitions)
│   └── storage.py       # In-memory task storage
├── comment/
│   ├── __init__.py
│   ├── model.py         # Comment data model
│   ├── validation.py    # Comment-specific validation
│   └── storage.py       # In-memory comment storage
├── label/
│   ├── __init__.py
│   ├── model.py         # Label data model
│   ├── validation.py    # Label-specific validation
│   └── storage.py       # In-memory label storage
└── facade.py            # Tracker class orchestrating all operations
```

---

## 10. Invariants

1. **Owner membership:** The project owner is always in the project's `members` set.
2. **Label-project binding:** Every label belongs to exactly one project; labels cannot be shared across projects.
3. **Task-project binding:** Every task belongs to exactly one project.
4. **Comment-task binding:** Every comment belongs to exactly one task.
5. **Cascade completeness:** Deleting a project removes all dependent entities with no orphans.
6. **No dangling references:** After any mutation, every stored ID reference points to an existing entity.
7. **Status monotonicity (partial):** Progress generally moves forward (`todo` → `in_progress` → `done`), with explicit revert/reopen paths.

---

## 11. Concurrency and Thread Safety

This specification does not require thread safety. All operations are synchronous and non-thread-safe. Callers must provide external synchronization if needed.

---

## 12. Example Usage

```python
from tracker import Tracker

t = Tracker()
alice = t.create_user("Alice")
bob = t.create_user("Bob")

proj = t.create_project(alice, "Project Alpha")
t.add_member(proj, bob, caller_uid=alice)

task1 = t.create_task(proj, "Design DB schema", alice)
t.assign_task(task1, bob)
t.set_status(task1, "in_progress")

comment1 = t.add_comment(task1, bob, "Started working on this")
label1 = t.add_label(proj, "backend")
t.attach_label(task1, label1)

t.set_status(task1, "done")

detail = t.task_detail(task1)
# {'id': 1, 'project_id': 1, 'title': 'Design DB schema', 'creator_id': 1,
#  'assignee_id': 2, 'status': 'done',
#  'labels': [{'id': 1, 'name': 'backend'}],
#  'comments': [{'id': 1, 'user_id': 2, 'text': 'Started working on this'}]}

tasks = t.list_tasks(proj, status="done")  # [detail]
```
