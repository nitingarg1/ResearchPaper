# Tracker Package Specification

## 1. Overview

The `tracker` package is an in-memory multi-entity project tracker implemented in Python. It provides functionality to manage Users, Projects, Tasks, Comments, and Labels with full referential integrity, permission controls, and status workflow enforcement.

The package is structured across multiple modules:
- `models/` - Data classes for each entity
- `validation/` - Validation logic for each entity
- `storage/` - In-memory storage for each entity
- `tracker.py` - Top-level facade class

## 2. Entities and Data Models

### 2.1 User

| Field   | Type    | Constraints          |
|---------|---------|----------------------|
| uid     | int     | Auto-incrementing, unique |
| name    | str     | Non-empty string, max 100 chars |

### 2.2 Project

| Field      | Type    | Constraints                    |
|------------|---------|--------------------------------|
| pid        | int     | Auto-incrementing, unique      |
| owner_uid  | int     | Must reference existing User   |
| name       | str     | Non-empty string, max 200 chars |
| members    | set[int]| Set of user IDs (includes owner) |
| created_at | float   | Unix timestamp                 |

### 2.3 Task

| Field       | Type            | Constraints                    |
|-------------|-----------------|--------------------------------|
| tid         | int             | Auto-incrementing, unique      |
| pid         | int             | Must reference existing Project |
| title       | str             | Non-empty string, max 500 chars |
| creator_uid | int             | Must reference existing User   |
| assignee_uid| int | None | Must reference existing User (if set), must be project member |
| status      | str             | One of: 'todo', 'in_progress', 'done' |
| labels      | set[int]        | Set of label IDs               |
| created_at  | float           | Unix timestamp                 |
| updated_at  | float           | Unix timestamp                 |

### 2.4 Comment

| Field      | Type    | Constraints                    |
|------------|---------|--------------------------------|
| cid        | int     | Auto-incrementing, unique      |
| tid        | int     | Must reference existing Task   |
| uid        | int     | Must reference existing User   |
| text       | str     | Non-empty string, max 2000 chars |
| created_at | float   | Unix timestamp                 |

### 2.5 Label

| Field | Type    | Constraints                    |
|-------|---------|--------------------------------|
| lid   | int     | Auto-incrementing, unique      |
| pid   | int     | Must reference existing Project |
| name  | str     | Non-empty string, max 50 chars, unique within project |

## 3. Module Structure

```
tracker/
├── __init__.py          # Exports Tracker class
├── models/
│   ├── __init__.py
│   ├── user.py          # User dataclass
│   ├── project.py       # Project dataclass
│   ├── task.py          # Task dataclass
│   ├── comment.py       # Comment dataclass
│   └── label.py         # Label dataclass
├── validation/
│   ├── __init__.py
│   ├── user.py          # User validation rules
│   ├── project.py       # Project validation rules
│   ├── task.py          # Task validation rules
│   ├── comment.py       # Comment validation rules
│   └── label.py         # Label validation rules
├── storage/
│   ├── __init__.py
│   ├── base.py          # Base storage interface
│   ├── user.py          # User in-memory storage
│   ├── project.py       # Project in-memory storage
│   ├── task.py          # Task in-memory storage
│   ├── comment.py       # Comment in-memory storage
│   └── label.py         # Label in-memory storage
└── tracker.py           # Top-level Tracker facade class
```

## 4. Public API

### 4.1 Top-level Import

```python
from tracker import Tracker
```

### 4.2 Tracker Class

```python
class Tracker:
    def __init__(self):
        """Initialize the tracker with empty storage for all entities."""
        pass

    def create_user(self, name: str) -> int:
        """Create a new user and return their user ID."""
        pass

    def create_project(self, owner_uid: int, name: str) -> int:
        """Create a new project and return its project ID. Owner is automatically added as a member."""
        pass

    def add_member(self, pid: int, uid: int) -> None:
        """Add a user as a member to a project. Only the project owner may add members."""
        pass

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        """Create a new task in a project and return its task ID. Creator must be a project member."""
        pass

    def assign_task(self, tid: int, uid: int) -> None:
        """Assign a task to a user. Assignee must be a project member."""
        pass

    def set_status(self, tid: int, status: str) -> None:
        """Set the status of a task. Status must be one of 'todo', 'in_progress', 'done' and follow legal transitions."""
        pass

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        """Add a comment to a task and return the comment ID. Commenter must be a project member."""
        pass

    def add_label(self, pid: int, name: str) -> int:
        """Add a label to a project and return the label ID. Label name must be unique within the project."""
        pass

    def attach_label(self, tid: int, lid: int) -> None:
        """Attach a label to a task. Task and label must belong to the same project."""
        pass

    def list_tasks(self, pid: int, status: Optional[str] = None) -> list:
        """List all tasks in a project, optionally filtered by status."""
        pass

    def delete_project(self, pid: int) -> None:
        """Delete a project and cascade: delete all its tasks, comments, and labels."""
        pass

    def task_detail(self, tid: int) -> dict:
        """Return detailed information about a task including assignee, status, labels, and comments."""
        pass
```

## 5. Permission Rules

### 5.1 Project Creation
- Any authenticated user (any valid user ID) can create a project.
- The creating user becomes the project owner and is automatically added as a member.

### 5.2 Adding Members
- Only the project owner may add members to a project.
- The user being added must exist.
- The user must not already be a member of the project.
- The owner is automatically a member of their own project.

### 5.3 Task Creation
- The creator must be a member of the project.
- The project must exist.

### 5.4 Task Assignment
- The assignee must be a member of the project that the task belongs to.
- The assignee must exist as a valid user.

### 5.5 Adding Comments
- The commenter must be a member of the project that the task belongs to.
- The commenter must exist as a valid user.

### 5.6 Adding Labels
- Labels are project-scoped; each label belongs to a specific project.
- Label names must be unique within a project (but can be duplicated across projects).

### 5.7 Attaching Labels
- The label must belong to the same project as the task.
- The label must not already be attached to the task.

### 5.8 Deleting Projects
- Any user can delete a project (no owner-only restriction specified in requirements).
- All associated tasks, comments, and labels are cascade-deleted.

## 6. Status Workflow and Legal Transitions

### 6.1 Status Values
- `todo` - Task is pending/not started
- `in_progress` - Task is currently being worked on
- `done` - Task is completed

### 6.2 Legal Transitions

| Current Status | Allowed Next Statuses    |
|----------------|--------------------------|
| `todo`         | `in_progress`            |
| `in_progress`  | `done`                   |
| `done`         | None (terminal state)    |

### 6.3 Rules
- When a task is created, its default status is `todo`.
- Once a task reaches `done`, it cannot be changed to any other status.
- Transitioning directly from `todo` to `done` is not allowed.
- Transitioning from `done` to `in_progress` or `todo` is not allowed.
- Invalid transitions raise an exception.

## 7. Cascade-Delete Behavior

When a project is deleted:

1. **Tasks**: All tasks belonging to the project are deleted.
2. **Comments**: All comments on those tasks are deleted (since comments belong to tasks, and tasks belong to projects).
3. **Labels**: All labels belonging to the project are deleted.
4. **Label Attachments**: All label attachments on deleted tasks are implicitly removed.

Order of deletion:
1. Delete all comments for all tasks in the project
2. Delete all label attachments for all tasks in the project
3. Delete all tasks in the project
4. Delete all labels in the project
5. Delete the project itself

## 8. Validation and Referential-Integrity Rules

### 8.1 User Validation
- `name` must be a non-empty string
- `name` length must be <= 100 characters
- User IDs are auto-generated and unique

### 8.2 Project Validation
- `name` must be a non-empty string
- `name` length must be <= 200 characters
- `owner_uid` must reference an existing user
- Project IDs are auto-generated and unique

### 8.3 Task Validation
- `title` must be a non-empty string
- `title` length must be <= 500 characters
- `pid` must reference an existing project
- `creator_uid` must reference an existing user
- `creator_uid` must be a member of the project
- `assignee_uid` (if set) must reference an existing user
- `assignee_uid` must be a member of the project
- `status` must be one of: 'todo', 'in_progress', 'done'
- Task IDs are auto-generated and unique

### 8.4 Comment Validation
- `text` must be a non-empty string
- `text` length must be <= 2000 characters
- `tid` must reference an existing task
- `uid` must reference an existing user
- `uid` must be a member of the project that the task belongs to
- Comment IDs are auto-generated and unique

### 8.5 Label Validation
- `name` must be a non-empty string
- `name` length must be <= 50 characters
- `pid` must reference an existing project
- `name` must be unique within the project
- Label IDs are auto-generated and unique

### 8.6 Referential Integrity
- All foreign key references must point to existing entities.
- Deleting a parent entity cascades to child entities as specified in Section 7.
- No orphaned records should exist after any operation.

## 9. Error Handling

All validation and permission errors should raise appropriate exceptions:
- `ValueError` for invalid input values
- `PermissionError` for authorization failures
- `KeyError` or `NotFoundException` for missing entities
- `DuplicateError` for uniqueness constraint violations

## 10. Implementation Notes

### 10.1 In-Memory Storage
- All data is stored in Python dictionaries keyed by entity ID.
- Auto-incrementing IDs are maintained via counters.
- No persistence - all data is lost when the process terminates.

### 10.2 Thread Safety
- The current specification does not require thread safety.
- Implementation may add thread safety as a future enhancement.

### 10.3 Time Tracking
- `created_at` and `updated_at` fields use Unix timestamps.
- `updated_at` is modified whenever task properties change.

## 11. Example Usage

```python
from tracker import Tracker

tracker = Tracker()

# Create users
user1_id = tracker.create_user("Alice")
user2_id = tracker.create_user("Bob")

# Create project
project_id = tracker.create_project(user1_id, "My Project")

# Add member
tracker.add_member(project_id, user2_id)

# Create task
task_id = tracker.create_task(project_id, "Implement feature", user1_id)

# Assign task
tracker.assign_task(task_id, user2_id)

# Update status
tracker.set_status(task_id, "in_progress")

# Add comment
comment_id = tracker.add_comment(task_id, user1_id, "Looking good!")

# Add and attach label
label_id = tracker.add_label(project_id, "enhancement")
tracker.attach_label(task_id, label_id)

# List tasks
tasks = tracker.list_tasks(project_id)
filtered_tasks = tracker.list_tasks(project_id, status="in_progress")

# Get task detail
detail = tracker.task_detail(task_id)

# Delete project (cascades)
tracker.delete_project(project_id)
```
