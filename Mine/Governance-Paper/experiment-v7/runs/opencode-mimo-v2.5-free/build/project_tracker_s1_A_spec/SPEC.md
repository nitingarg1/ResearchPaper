# tracker — In-Memory Multi-Entity Project Tracker

## 1. Overview

`tracker` is a Python package exposing an in-memory project tracker with five entity types: **Users**, **Projects**, **Tasks**, **Comments**, and **Labels**. All state lives in Python data structures; nothing is persisted to disk.

The public entry point is:

```python
from tracker import Tracker
```

---

## 2. Entities and Data Models

### 2.1 User

| Field  | Type | Notes |
|--------|------|-------|
| `id`   | `str` | Auto-generated unique identifier (e.g. `"u1"`, `"u2"`, …) |
| `name` | `str` | Non-empty, non-whitespace-only string |

### 2.2 Project

| Field     | Type   | Notes |
|-----------|--------|-------|
| `id`      | `str`  | Auto-generated unique identifier (e.g. `"p1"`, `"p2"`, …) |
| `name`    | `str`  | Non-empty, non-whitespace-only string |
| `owner_id`| `str`  | References a valid User id; immutable after creation |

A project maintains an ordered set of member User ids (initially containing only the owner).

### 2.3 Task

| Field        | Type     | Notes |
|--------------|----------|-------|
| `id`         | `str`    | Auto-generated unique identifier (e.g. `"t1"`, `"t2"`, …) |
| `project_id` | `str`    | References a valid Project id; immutable after creation |
| `title`      | `str`    | Non-empty, non-whitespace-only string |
| `creator_id` | `str`    | References a valid User id; immutable after creation |
| `assignee_id`| `str` or `None` | Initially `None`; references a valid User id |
| `status`     | `str`    | One of `"todo"`, `"in_progress"`, `"done"`; initial value `"todo"` |
| `label_ids`  | `list[str]` | Ordered list of attached Label ids (initially empty) |

### 2.4 Comment

| Field      | Type   | Notes |
|------------|--------|-------|
| `id`       | `str`  | Auto-generated unique identifier (e.g. `"c1"`, `"c2"`, …) |
| `task_id`  | `str`  | References a valid Task id |
| `author_id`| `str`  | References a valid User id; immutable after creation |
| `text`     | `str`  | Non-empty, non-whitespace-only string |

### 2.5 Label

| Field       | Type   | Notes |
|-------------|--------|-------|
| `id`        | `str`  | Auto-generated unique identifier (e.g. `"l1"`, `"l2"`, …) |
| `project_id`| `str`  | References a valid Project id; immutable after creation |
| `name`      | `str`  | Non-empty, non-whitespace-only string; unique within a project |

---

## 3. Auto-Generated IDs

Each entity type uses an independent counter. The first created entity of a type receives `"<prefix>1"`, the second `"<prefix>2"`, and so on. Prefixes:

| Entity  | Prefix |
|---------|--------|
| User    | `u`    |
| Project | `p`    |
| Task    | `t`    |
| Comment | `c`    |
| Label   | `l`    |

Counters are never reset, even after deletions.

---

## 4. Public API

### 4.1 `create_user(name: str) -> str`

**Returns:** User id.

**Validation:**
- `name` must be a `str`.
- `name.strip()` must be non-empty.

**Errors:** Raises `ValueError` if validation fails.

### 4.2 `create_project(owner_uid: str, name: str) -> str`

**Returns:** Project id.

**Validation:**
- `owner_uid` must reference an existing User.
- `name` must be a non-empty, non-whitespace-only string.

**Side effects:**
- The owner is automatically added as the first member of the project.

**Errors:** Raises `ValueError` if validation fails or the user does not exist.

### 4.3 `add_member(pid: str, uid: str) -> None`

**Validation:**
- `pid` must reference an existing Project.
- `uid` must reference an existing User.
- The caller's identity is not relevant; the operation is governed by the rule below.

**Permission rule:** Only the project owner (the user who created the project) may add members. There is no explicit caller parameter; instead, the method must be called such that the system can verify the owner. Because the API has no session/caller concept, this method requires that the caller **explicitly provide the owner's user id** via a dedicated parameter or that the Tracker internally records who initiated each call. For simplicity in this design, `add_member` shall accept an additional `caller_uid: str` parameter as the first argument:

```python
add_member(caller_uid: str, pid: str, uid: str) -> None
```

- `caller_uid` must equal the project's `owner_id`.
- `uid` must not already be a member of the project.

**Errors:** Raises `PermissionError` if the caller is not the owner. Raises `ValueError` if any referenced entity does not exist or the user is already a member.

### 4.4 `create_task(pid: str, title: str, creator_uid: str) -> str`

**Returns:** Task id.

**Validation:**
- `pid` must reference an existing Project.
- `title` must be a non-empty, non-whitespace-only string.
- `creator_uid` must reference an existing User who is a member of project `pid`.

**Side effects:**
- The new task's `status` is initialized to `"todo"`.
- The new task's `assignee_id` is initialized to `None`.
- The new task's `label_ids` is initialized to `[]`.

**Errors:** Raises `ValueError` if validation fails or the creator is not a project member.

### 4.5 `assign_task(tid: str, uid: str) -> None`

**Validation:**
- `tid` must reference an existing Task.
- `uid` must reference an existing User who is a member of the task's parent project.

**Side effects:**
- Sets `assignee_id` to `uid`.

**Errors:** Raises `ValueError` if validation fails, the user is not a project member, or the task does not exist.

### 4.6 `set_status(tid: str, status: str) -> None`

**Validation:**
- `tid` must reference an existing Task.
- `status` must be one of `"todo"`, `"in_progress"`, `"done"`.

**Legal transitions (see Section 5):**

| Current Status   | Allowed Target Statuses          |
|------------------|----------------------------------|
| `"todo"`         | `"in_progress"`                  |
| `"in_progress"`  | `"todo"`, `"done"`               |
| `"done"`         | (no transitions allowed)         |

**Errors:** Raises `ValueError` if the task does not exist, the status string is invalid, or the transition is not legal.

### 4.7 `add_comment(tid: str, uid: str, text: str) -> str`

**Returns:** Comment id.

**Validation:**
- `tid` must reference an existing Task.
- `uid` must reference an existing User who is a member of the task's parent project.
- `text` must be a non-empty, non-whitespace-only string.

**Errors:** Raises `ValueError` if validation fails or the commenter is not a project member.

### 4.8 `add_label(pid: str, name: str) -> str`

**Returns:** Label id.

**Validation:**
- `pid` must reference an existing Project.
- `name` must be a non-empty, non-whitespace-only string.
- `name` must be unique among all labels belonging to project `pid` (case-sensitive comparison).

**Errors:** Raises `ValueError` if validation fails or a label with the same name already exists in the project.

### 4.9 `attach_label(tid: str, lid: str) -> None`

**Validation:**
- `tid` must reference an existing Task.
- `lid` must reference an existing Label.
- The label's `project_id` must equal the task's `project_id` (labels can only be attached to tasks in the same project).
- The label must not already be attached to the task (idempotent: no error, but no duplicate).

**Side effects:**
- Appends `lid` to the task's `label_ids` if not already present.

**Errors:** Raises `ValueError` if the task or label does not exist, or the label belongs to a different project.

### 4.10 `list_tasks(pid: str, status: str | None = None) -> list[dict]`

**Returns:** A list of task dictionaries for the given project. Each dictionary contains the task's fields (`id`, `project_id`, `title`, `creator_id`, `assignee_id`, `status`, `label_ids`).

**Optional filter:** If `status` is provided (non-`None`), only tasks whose `status` equals the given value are returned.

**Validation:**
- `pid` must reference an existing Project.
- If `status` is not `None`, it must be one of `"todo"`, `"in_progress"`, `"done"`.

**Ordering:** Tasks are returned in insertion order (the order they were created).

**Errors:** Raises `ValueError` if the project does not exist or the status value is invalid.

### 4.11 `delete_project(pid: str) -> None`

**Validation:**
- `pid` must reference an existing Project.

**Side effects — cascade delete (see Section 6):**
1. Delete all Comments whose `task_id` references a Task in the project.
2. Delete all Tasks whose `project_id` equals `pid`.
3. Delete all Labels whose `project_id` equals `pid`.
4. Delete the Project itself.

After deletion, `pid` is no longer valid; any subsequent operation referencing it raises `ValueError`.

**Errors:** Raises `ValueError` if the project does not exist.

### 4.12 `task_detail(tid: str) -> dict`

**Returns:** A dictionary representing the task, containing the following keys:

| Key           | Type        | Description |
|---------------|-------------|-------------|
| `"id"`        | `str`       | Task id |
| `"project_id"`| `str`       | Parent project id |
| `"title"`     | `str`       | Task title |
| `"creator_id"`| `str`       | Creator user id |
| `"assignee_id"`| `str` or `None` | Assignee user id, or `None` |
| `"status"`    | `str`       | Current status |
| `"labels"`    | `list[str]` | List of label names (not ids), in attachment order |
| `"comments"`  | `list[dict]`| List of comment dicts (see below), in creation order |

Each comment dict in `"comments"` contains:

| Key         | Type  | Description |
|-------------|-------|-------------|
| `"id"`      | `str` | Comment id |
| `"author_id"`| `str`| Author user id |
| `"text"`    | `str` | Comment text |

**Validation:**
- `tid` must reference an existing Task.

**Errors:** Raises `ValueError` if the task does not exist.

---

## 5. Status Workflow

The task status field accepts exactly three values:

```
"todo"  →  "in_progress"  →  "done"
```

**Legal transitions:**

| From          | To              | Allowed? |
|---------------|-----------------|----------|
| `"todo"`      | `"in_progress"` | Yes      |
| `"todo"`      | `"done"`        | No       |
| `"in_progress"` | `"todo"`      | Yes      |
| `"in_progress"` | `"done"`     | Yes      |
| `"done"`      | `"todo"`        | No       |
| `"done"`      | `"in_progress"` | No       |

A task may not transition to the same status it already has (i.e., setting status to the current value is a no-op that raises `ValueError`).

**Rationale:** This models a simple workflow: work starts (`todo` → `in_progress`), can be paused (`in_progress` → `todo`), and is eventually completed (`in_progress` → `done`). Once done, the task is final.

---

## 6. Cascade Delete Behavior

When `delete_project(pid)` is called:

1. **Identify all tasks** belonging to the project (all Task entities where `project_id == pid`).
2. **Delete all comments** referencing any of those tasks. Iterate over every Comment entity and remove those whose `task_id` is in the set of identified task ids.
3. **Delete all identified tasks.**
4. **Delete all labels** belonging to the project (all Label entities where `project_id == pid`). Note: this occurs after tasks are deleted, so no label-attachment integrity check applies.
5. **Delete the project entity itself.**

**Ordering matters:** Comments must be deleted before tasks (since comments reference tasks), and tasks must be deleted before labels are deleted from the project (though labels are independent of tasks, it simplifies cleanup). The project itself is deleted last.

After cascade deletion:
- The project id is no longer valid.
- All task ids from the project are no longer valid.
- All comment ids from those tasks are no longer valid.
- All label ids from the project are no longer valid.
- Any attempt to reference these ids in subsequent operations raises `ValueError`.

**Unattached comments and labels:** There are no orphaned entities. Comments only exist in the context of tasks; tasks only exist in the context of projects. All are cleaned up on project deletion.

---

## 7. Validation and Referential Integrity Rules

### 7.1 General Entity Validation

- All string fields that represent names, titles, or text must be non-empty after stripping whitespace.
- All id fields must reference entities that exist at the time of the operation.

### 7.2 Referential Integrity Constraints

| Constraint | Enforced By |
|------------|-------------|
| Project owner must be a valid User | `create_project` |
| Task creator must be a valid User who is a member of the task's project | `create_task` |
| Task assignee must be a valid User who is a member of the task's project | `assign_task` |
| Comment author must be a valid User who is a member of the comment's task's project | `add_comment` |
| Label belongs to exactly one project; labels can only be attached to tasks in the same project | `attach_label` |
| Labels have unique names within a project | `add_label` |

### 7.3 Membership Rules

- A user becomes a project member either by being the owner (automatic on project creation) or by being explicitly added via `add_member`.
- Membership is required for: creating tasks, assigning tasks, and adding comments within a project.
- There is no API to remove a member or transfer ownership.
- A user may be added as a member to the same project only once (duplicate additions are rejected).

### 7.4 Idempotency and Edge Cases

- `add_member` for an already-member user: raises `ValueError`.
- `attach_label` for an already-attached label: **no-op** (does not raise; the label is not duplicated).
- `set_status` to the current status: raises `ValueError` (no-op transitions are disallowed).
- Operations on non-existent ids: always raise `ValueError`.

---

## 8. Error Handling

All errors are raised as Python exceptions:

| Exception | When |
|-----------|------|
| `ValueError` | Invalid input, missing entity, referential integrity violation, illegal status transition, duplicate membership, invalid status string |
| `PermissionError` | Caller is not the project owner (only applicable to `add_member`) |

No error is silently swallowed. Every invalid operation produces an exception with a descriptive message.

---

## 9. Module Structure

The package shall be organized into the following modules under the `tracker/` directory:

```
tracker/
├── __init__.py          # Exports Tracker class
├── tracker.py           # Tracker facade class
├── models.py            # Data classes / NamedTuples for User, Project, Task, Comment, Label
├── validation.py        # Input validation helpers
├── storage.py           # In-memory storage (dict-based registries for each entity)
├── user.py              # User-specific operations
├── project.py           # Project-specific operations
├── task.py              # Task-specific operations
├── comment.py           # Comment-specific operations
└── label.py             # Label-specific operations
```

**`__init__.py`** exposes only `Tracker`:
```python
from tracker.tracker import Tracker
```

**`tracker.py`** contains the `Tracker` class, which delegates to the per-entity modules.

---

## 10. Implementation Notes

- All id generation is centralized in `storage.py` (or a shared utility) to maintain consistent counters.
- The `Tracker` class holds references to storage and passes them to per-entity modules.
- No external dependencies; the package uses only the Python standard library.
- The package is designed for single-threaded use; no locking or concurrency control is needed.
- All methods are synchronous and return immediately.
