VALID_STATUSES = ("todo", "in_progress", "done")

LEGAL_TRANSITIONS = {
    "todo": ("in_progress",),
    "in_progress": ("done",),
    "done": (),
}


def validate_task_title(title):
    if not title or not isinstance(title, str) or not title.strip():
        raise ValueError("Task title must be a non-empty string")
    return title.strip()


def validate_status_transition(current, new):
    if new not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{new}'. Must be one of {VALID_STATUSES}")
    allowed = LEGAL_TRANSITIONS.get(current, ())
    if new not in allowed:
        raise ValueError(
            f"Cannot transition from '{current}' to '{new}'. "
            f"Allowed transitions from '{current}': {allowed or 'none'}"
        )
