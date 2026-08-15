# Project Tracker — Specification

## 1. Overview

`tracker` is a Python package implementing an in-memory multi-entity project tracker.
It exposes a single facade class `Tracker` importable via:

```python
from tracker import Tracker
```

All state lives in memory (no persistence). The package is split across multiple modules covering model definitions, validation logic, and storage per entity.

---

## 2. Entities and Data Models

### 2.1 User

| Field  | Type   | Constraints            |
|--------|--------|------------------------|
| `id`   | `int`  | Auto-increment, unique, positive |
| `name` | `str`  | Non-empty, stripped of leading/trailing whitespace |

### 2.2 Project

| Field      | Type       | Constraints                                  |
|------------|------------|----------------------------------------------|
| `id`       | `int`      | Auto-increment, unique, positive             |
| `name`     | `str`      | Non-empty, stripped of leading/trailing whitespace |
| `owner_uid`| `int`      | Must reference an existing User              |
| `members`  | `set[int]` | Set of User IDs; always contains the owner; no duplicates |

### 2.3 Task

| Field          | Type       | Constraints                                       |
|----------------|------------|----------------------------------------------------|
| `id`           | `int`      | Auto-increment, unique, positive                   |
| `project_id`   | `int`      | Must reference an existing Project                 |
| `title`        | `str`      | Non-empty, stripped of leading/trailing whitespace |
| `creator_uid`  | `int`      | Must reference an existing User; must be a member of the project at creation time |
| `assignee_uid` | `int` or `None` | `None` initially; when set, must reference an existing User who is a member of the task's project |
| `status`       | `str`      | One of `"todo"`, `"in_progress"`, `"done"`; defaults to `"todo"` on creation |
| `label_ids`    | `set[int]` | Set of Label IDs attached to this task; no duplicates |
| `comment_ids`  | `list[int]`| Ordered list of Comment IDs; order reflects insertion order |

### 2.4 Comment

| Field        | Type       | Constraints                                       |
|--------------|------------|----------------------------------------------------|
| `id`         | `int`      | Auto-increment, unique, positive                   |
| `task_id`    | `int`      | Must reference an existing Task                    |
| `user_id`    | `int`      | Must reference an existing User; must be a member of the comment's task's project at creation time |
| `text`       | `str`      | Non-empty, stripped of leading/trailing whitespace |
| `timestamp`  | `float`    | Unix timestamp (seconds) recorded at creation time; immutable once set |

### 2.5 Label

| Field        | Type   | Constraints                                       |
|--------------|--------|----------------------------------------------------|
| `id`         | `int`  | Auto-increment, unique, positive                   |
| `project_id` | `int`  | Must reference an existing Project                 |
| `name`       | `str`  | Non-empty, stripped of leading/trailing whitespace; unique within a single project (no two labels with the same name in the same project) |

---

## 3. Public API — `Tracker` Class

### 3.1 `create_user(name: str) -> int`

Creates a new User and returns its assigned ID.

- **Validation:**
  - `name` must be a `str`.
  - After stripping whitespace, `name` must be non-empty.
- **Side effects:** Allocates a new User with an auto-incremented ID.
- **Returns:** The new user's integer ID.

### 3.2 `create_project(owner_uid: int, name: str) -> int`

Creates a new Project owned by the specified user and returns its assigned ID.

- **Validation:**
  - `owner_uid` must reference an existing User.
  - `name` must be a `str`; after stripping, must be non-empty.
- **Side effects:** Allocates a new Project with auto-incremented ID. The owner is automatically added as the first member.
- **Returns:** The new project's integer ID.
- **Errors:** Raises an error if `owner_uid` does not refer to an existing User.

### 3.3 `add_member(pid: int, uid: int) -> None`

Adds a user as a member of the specified project.

- **Permission:** Only the project's owner may add members.
- **Validation:**
  - `pid` must reference an existing Project.
  - `uid` must reference an existing User.
  - The caller must be the owner of project `pid`. (Note: this method has no explicit caller parameter; the "owner" check applies only if the method is called on behalf of an owner — see §5 for the access-control model.)
  - `uid` must not already be a member of `pid`.
- **Side effects:** Adds `uid` to the project's `members` set.
- **Errors:** Raises an error if any validation or permission check fails.

### 3.4 `create_task(pid: int, title: str, creator_uid: int) -> int`

Creates a new Task in the specified project and returns its assigned ID.

- **Permission:** The creator must be a member of the specified project.
- **Validation:**
  - `pid` must reference an existing Project.
  - `title` must be a `str`; after stripping, must be non-empty.
  - `creator_uid` must reference an existing User.
  - `creator_uid` must be a member of project `pid`.
- **Side effects:** Allocates a new Task with auto-incremented ID. The task's `status` is set to `"todo"`. The `assignee_uid` is `None`. The `label_ids` set and `comment_ids` list are empty.
- **Returns:** The new task's integer ID.
- **Errors:** Raises an error if any validation or permission check fails.

### 3.5 `assign_task(tid: int, uid: int) -> None`

Assigns a user to the specified task (sets the task's `assignee_uid`).

- **Permission:** The assignee must be a member of the task's project.
- **Validation:**
  - `tid` must reference an existing Task.
  - `uid` must reference an existing User.
  - `uid` must be a member of the project to which task `tid` belongs.
- **Side effects:** Sets the task's `assignee_uid` to `uid`.
- **Errors:** Raises an error if any validation or permission check fails.

### 3.6 `set_status(tid: int, status: str) -> None`

Changes the status of the specified task.

- **Validation:**
  - `tid` must reference an existing Task.
  - `status` must be one of `"todo"`, `"in_progress"`, or `"done"` (exact string match, case-sensitive).
  - The transition from the task's current status to the requested `status` must be a legal transition (see §4).
- **Side effects:** Updates the task's `status` field to the new value.
- **Errors:** Raises an error if the task does not exist, the status value is invalid, or the transition is not legal.

### 3.7 `add_comment(tid: int, uid: int, text: str) -> int`

Adds a text comment to the specified task and returns the comment's assigned ID.

- **Permission:** The commenter must be a member of the task's project.
- **Validation:**
  - `tid` must reference an existing Task.
  - `uid` must reference an existing User.
  - `uid` must be a member of the project to which task `tid` belongs.
  - `text` must be a `str`; after stripping, must be non-empty.
- **Side effects:** Allocates a new Comment with auto-incremented ID. The comment's `timestamp` is set to the current time (`time.time()`). The comment's ID is appended to the task's `comment_ids` list.
- **Returns:** The new comment's integer ID.
- **Errors:** Raises an error if any validation or permission check fails.

### 3.8 `add_label(pid: int, name: str) -> int`

Creates a new Label scoped to the specified project and returns its assigned ID.

- **Validation:**
  - `pid` must reference an existing Project.
  - `name` must be a `str`; after stripping, must be non-empty.
  - No label with the same (project-scoped) name may already exist in project `pid`.
- **Side effects:** Allocates a new Label with auto-incremented ID.
- **Returns:** The new label's integer ID.
- **Errors:** Raises an error if the project does not exist or the label name is a duplicate within the project.

### 3.9 `attach_label(tid: int, lid: int) -> None`

Attaches an existing label to the specified task.

- **Validation:**
  - `tid` must reference an existing Task.
  - `lid` must reference an existing Label.
  - The label's `project_id` must equal the task's `project_id` (labels are project-scoped).
  - The label must not already be attached to the task (no duplicates).
- **Side effects:** Adds `lid` to the task's `label_ids` set.
- **Errors:** Raises an error if any validation check fails.

### 3.10 `list_tasks(pid: int, status: str | None = None) -> list[dict]`

Returns a list of tasks belonging to the specified project, optionally filtered by status.

- **Validation:**
  - `pid` must reference an existing Project.
  - If `status` is not `None`, it must be one of `"todo"`, `"in_progress"`, or `"done"`.
- **Returns:** A list of dictionaries, one per matching task, each containing at minimum:
  ```python
  {
      "id": int,
      "project_id": int,
      "title": str,
      "creator_uid": int,
      "assignee_uid": int | None,
      "status": str,
      "label_ids": list[int],
      "comment_ids": list[int],
  }
  ```
  The list is ordered by task ID ascending. If `status` is `None`, all tasks in the project are returned. If `status` is provided, only tasks whose `status` field matches are returned.
- **Errors:** Raises an error if `pid` does not refer to an existing Project or `status` is invalid.

### 3.11 `delete_project(pid: int) -> None`

Deletes the specified project and all associated data (cascade delete).

- **Validation:**
  - `pid` must reference an existing Project.
- **Side effects (cascade):**
  1. All Comments belonging to any Task in project `pid` are deleted.
  2. All Tasks in project `pid` are deleted.
  3. all Labels in project `pid` are deleted.
  4. The Project `pid` itself is deleted.
  5. The project is removed from any internal references (e.g., removed from the owner's project list, if such a list is maintained).
- **Errors:** Raises an error if `pid` does not refer to an existing Project.
- **Postconditions:** After deletion, `pid` is no longer a valid project ID. Any attempt to reference `pid` in subsequent operations must raise an error.

### 3.12 `task_detail(tid: int) -> dict`

Returns a detailed dictionary representation of the specified task.

- **Validation:**
  - `tid` must reference an existing Task.
- **Returns:** A dictionary containing:
  ```python
  {
      "id": int,
      "project_id": int,
      "title": str,
      "creator_uid": int,
      "assignee_uid": int | None,
      "status": str,
      "label_ids": list[int],
      "comments": [
          {
              "id": int,
              "task_id": int,
              "user_id": int,
              "text": str,
              "timestamp": float,
          },
          ...
      ],
  }
  ```
  The `comments` field contains a list of full comment dictionaries (not just IDs), ordered by comment ID ascending (i.e., insertion order). The `label_ids` field is a list of integer label IDs (converted from the internal set for deterministic ordering; sorted ascending).
- **Errors:** Raises an error if `tid` does not refer to an existing Task.

---

## 4. Status Workflow and Legal Transitions

### 4.1 Defined Statuses

| Value            | Description                                 |
|------------------|---------------------------------------------|
| `"todo"`         | Task is pending; not yet started.           |
| `"in_progress"`  | Task is actively being worked on.           |
| `"done"`         | Task is completed.                          |

### 4.2 Legal Transitions

| Current Status    | Allowed Target Statuses                     |
|-------------------|----------------------------------------------|
| `"todo"`          | `"in_progress"`, `"done"`                   |
| `"in_progress"`   | `"done"`, `"todo"`                          |
| `"done"`          | *(none — terminal state)*                    |

Formally, the transition function is:

```
transitions = {
    "todo":        {"in_progress", "done"},
    "in_progress": {"done", "todo"},
    "done":        set(),   # terminal — no outgoing transitions
}
```

A call to `set_status` that attempts a transition not in this table raises an error. The default initial status for a newly created task is `"todo"`.

---

## 5. Access-Control Model

This section clarifies how "caller" identity is determined for permission checks.

### 5.1 Owner-only Operations

Only the project owner may call `add_member(pid, uid)`. The method signature does not include an explicit caller argument; the Tracker must maintain an association between each project and its owner. The ownership is set at `create_project` time and is immutable (there is no `transfer_ownership` method in this spec).

**Implementation note:** Since the API does not provide a caller parameter, the Tracker facade must either (a) accept the owner's identity as an implicit parameter (e.g., through a method argument or a context variable), or (b) the specification requires that the caller passes the owner's `uid` as part of the call. For this implementation, the convention is:

- `add_member(pid, uid)` — the owner check requires that `pid.owner_uid == caller_uid`. To support this without a context variable, the method `add_member` will accept an **implicit owner assertion**: the caller must be the project owner. The Tracker must internally track who is calling. **Decision: The Tracker will expose a `current_user` context.** Alternatively, the simpler convention adopted here is that `add_member` itself does not take a caller argument, and the spec simply documents that only the owner may invoke it; the implementation enforces this by checking internal state. For this in-memory implementation, since all calls come from the same process, the caller identity is determined by the `uid` parameter where applicable and by internal state for owner checks.

**Final convention for this spec:** Methods that require "project membership" check accept a `uid` parameter that identifies the acting user. The membership check uses that `uid`. The owner-only check in `add_member` compares the `uid` parameter (the user being added) against the project owner — but more precisely, the owner check applies to **who calls** `add_member`. Since the API does not have a caller parameter, the spec mandates:

- `add_member(pid, uid)` — The Tracker must verify that the caller is the project owner. To make this testable and enforceable, the Tracker class will accept an optional `caller_uid` in a separate method or the method signature will be augmented. **However, to keep the API as specified in §3, the simplest correct interpretation is: `add_member` requires that the caller be the owner, and the caller's identity is inferred from context. For testing and deterministic behavior, the spec requires the Tracker to support a `set_current_user(uid)` method or equivalent.**

**Revised for clarity:** The public API methods that involve a "user" parameter (`create_project(owner_uid, ...)`, `create_task(..., creator_uid)`, `assign_task(tid, uid)`, `add_comment(tid, uid, ...)`) use that parameter as both the acting user and the entity reference. For `add_member(pid, uid)`, the spec requires an additional owner check. The implementation must provide a way to identify the caller. **The spec therefore defines the following additional method:**

### 5.1.1 `set_caller(uid: int) -> None`

Sets the identity of the current caller for subsequent operations. All permission checks that require "the caller is the owner" or "the caller is a member" use this identity.

- **Validation:** `uid` must reference an existing User.
- **Side effects:** Updates the Tracker's internal `current_user` state.
- **Errors:** Raises an error if `uid` does not refer to an existing User.

**Note:** This method is part of the public API and is required to make owner-only checks (like `add_member`) enforceable. All other methods that accept a `uid` parameter use that parameter directly for membership checks; `set_caller` is only consulted for methods that lack an explicit acting-user parameter (currently only `add_member`).

### 5.2 Membership-Required Operations

The following operations require the acting user to be a member of the relevant project:

| Operation          | Acting user identified by | Project determined by |
|--------------------|---------------------------|-----------------------|
| `create_task`      | `creator_uid` param       | `pid` param           |
| `assign_task`      | `uid` param               | task's `project_id`   |
| `add_comment`      | `uid` param               | task's `project_id`   |

For `add_member`, the acting user is the value returned by `set_caller`, and the project is `pid`.

---

## 6. Validation Rules (Comprehensive)

### 6.1 Type Checks

All parameters must be of the correct Python type:

| Parameter    | Expected Type |
|--------------|---------------|
| `name` (User/Project/Task/Label) | `str` |
| `title`      | `str` |
| `text`       | `str` |
| `pid`, `uid`, `tid`, `lid`, `creator_uid`, `owner_uid`, `assignee_uid` | `int` |
| `status`     | `str` |

Type mismatches raise a `TypeError` (or a domain-specific `TrackerError` subclass).

### 6.2 Existence Checks

Every ID parameter that references an entity must point to an existing entity. If the referenced entity has been deleted (or was never created), a `LookupError` (or domain-specific subclass) is raised.

### 6.3 Uniqueness Checks

| Constraint                          | Scope                |
|-------------------------------------|----------------------|
| User ID uniqueness                  | Global (auto-assigned, guaranteed) |
| Project ID uniqueness               | Global (auto-assigned, guaranteed) |
| Task ID uniqueness                  | Global (auto-assigned, guaranteed) |
| Comment ID uniqueness               | Global (auto-assigned, guaranteed) |
| Label ID uniqueness                 | Global (auto-assigned, guaranteed) |
| Label name uniqueness               | Per-project          |
| No duplicate members in a project   | Per-project          |
| No duplicate labels on a task       | Per-task             |

### 6.4 Non-Empty / Whitespace Checks

All string fields (`name`, `title`, `text`) must be non-empty after stripping leading and trailing whitespace. Empty or whitespace-only strings are rejected.

---

## 7. Referential Integrity Rules

### 7.1 Foreign-Key Constraints

| Source Entity | Field          | Must Reference    |
|---------------|----------------|--------------------|
| Project       | `owner_uid`    | An existing User   |
| Task          | `project_id`   | An existing Project|
| Task          | `creator_uid`  | An existing User   |
| Task          | `assignee_uid` | An existing User (if not `None`) |
| Comment       | `task_id`      | An existing Task   |
| Comment       | `user_id`      | An existing User   |
| Label         | `project_id`   | An existing Project|

### 7.2 Membership Constraints

| Operation          | User must be member of         |
|--------------------|--------------------------------|
| `create_task`      | The project identified by `pid` |
| `assign_task`      | The task's project              |
| `add_comment`      | The task's project              |
| `add_member`       | Caller must be owner of `pid`  |

### 7.3 Cascade-Delete Rules (§3.11)

When `delete_project(pid)` is called:

1. For every Task `t` where `t.project_id == pid`:
   a. Delete every Comment `c` where `c.task_id == t.id`.
   b. Delete Task `t`.
2. For every Label `l` where `l.project_id == pid`:
   a. Delete Label `l`.
3. Delete the Project `pid`.

No other entities are affected. Users are never deleted by cascade. Comments, Tasks, and Labels belonging to other projects are unaffected.

### 7.4 Post-Delete Referential Integrity

After a cascade delete, all IDs associated with the deleted project's tasks, comments, and labels become invalid. Any subsequent operation referencing those IDs must raise a `LookupError` (or equivalent).

---

## 8. Error Handling

All errors raised by the Tracker are subclasses of a base `TrackerError` (or equivalent). Specific error subtypes:

| Error Class              | When Raised                                              |
|--------------------------|----------------------------------------------------------|
| `InvalidArgument`        | Type mismatch, empty string, invalid status value, etc.  |
| `NotFoundError`          | Referenced entity does not exist (including after cascade-delete) |
| `PermissionError`        | Owner-only or membership check fails                     |
| `DuplicateError`         | Duplicate member, duplicate label name, duplicate label on task |
| `InvalidTransition`      | Status transition is not legal per §4                    |

---

## 9. Module Structure (Implementation Guidance)

The package is split into the following modules under `tracker/`:

```
tracker/
├── __init__.py          # Exports Tracker class
├── tracker.py           # Tracker facade class (public API)
├── models.py            # Dataclass or namedtuple definitions for User, Project, Task, Comment, Label
├── validation.py        # All validation functions (type checks, existence checks, whitespace, etc.)
├── storage.py           # In-memory storage containers (dicts by ID, indexes)
├── user.py              # User-specific operations (create_user, user lookup)
├── project.py           # Project-specific operations (create_project, add_member, delete_project)
├── task.py              # Task-specific operations (create_task, assign_task, set_status, list_tasks, task_detail)
├── comment.py           # Comment-specific operations (add_comment)
├── label.py             # Label-specific operations (add_label, attach_label)
└── errors.py            # TrackerError and subclasses
```

The `Tracker` class in `tracker.py` acts as the facade, delegating to the entity-specific modules. Each entity module imports from `models.py`, `validation.py`, and `storage.py` as needed.

---

## 10. Deterministic Ordering

- **ID assignment:** IDs are assigned in strict ascending order starting from 1. The first User created gets ID 1, the first Project gets ID 1, etc. Each entity type has its own independent counter.
- **`list_tasks` return order:** Tasks are returned sorted by task ID ascending.
- **`task_detail` comments order:** Comments are returned in the order they were added (append order), which corresponds to ascending comment ID.
- **`task_detail` label_ids order:** Label IDs are returned sorted in ascending order (converted from the internal set).

---

## 11. Thread Safety

This specification does not require thread safety. All operations are assumed to run in a single-threaded context. If thread safety is needed, it must be added externally.

---

## 12. Persistence

All state is held in memory. There is no persistence, serialization, or database backing. Restarting the process discards all data.

---

## 13. Summary of All Public Methods

| Method                         | Returns   | Notes                                    |
|--------------------------------|-----------|------------------------------------------|
| `create_user(name)`            | `int`     | User ID                                  |
| `create_project(owner_uid, name)` | `int`  | Project ID                               |
| `add_member(pid, uid)`         | `None`    | Owner-only (via `set_caller`)            |
| `create_task(pid, title, creator_uid)` | `int` | Task ID                           |
| `assign_task(tid, uid)`        | `None`    | Assignee must be project member          |
| `set_status(tid, status)`      | `None`    | Legal transitions only                   |
| `add_comment(tid, uid, text)`  | `int`     | Comment ID                               |
| `add_label(pid, name)`         | `int`     | Label ID; unique per project             |
| `attach_label(tid, lid)`       | `None`    | Label must belong to same project as task |
| `list_tasks(pid, status=None)` | `list[dict]` | Filtered by status if provided      |
| `delete_project(pid)`          | `None`    | Cascade deletes tasks, comments, labels  |
| `task_detail(tid)`             | `dict`    | Full task with nested comments           |
| `set_caller(uid)`              | `None`    | Sets caller identity for owner checks    |

---

## 14. Example Usage

```python
from tracker import Tracker

t = Tracker()

# Create users
alice = t.create_user("Alice")
bob = t.create_user("Bob")

# Alice creates a project
proj = t.create_project(alice, "My Project")

# Alice adds Bob as a member (Alice is owner)
t.set_caller(alice)
t.add_member(proj, bob)

# Bob creates a task
task = t.create_task(proj, "Fix bug", bob)

# Bob assigns the task to Alice
t.assign_task(task, alice)

# Bob sets status to in_progress
t.set_status(task, "in_progress")

# Alice adds a comment
t.add_comment(task, alice, "Working on it")

# Add a label and attach it
label = t.add_label(proj, "urgent")
t.attach_label(task, label)

# List tasks
tasks = t.list_tasks(proj)
# [{"id": 1, "title": "Fix bug", "status": "in_progress", ...}]

# Get task detail
detail = t.task_detail(task)
# {"id": 1, "title": "Fix bug", "status": "in_progress",
#  "assignee_uid": 1, "labels": [1],
#  "comments": [{"id": 1, "text": "Working on it", ...}]}

# Delete project (cascades)
t.delete_project(proj)
```
