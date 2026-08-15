VALID_STATUSES = {"todo", "in_progress", "done"}
LEGAL_TRANSITIONS = {
    "todo": {"in_progress"},
    "in_progress": {"done"},
    "done": set(),
}


def validate_task_title(title: str) -> None:
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title must be a non-empty string.")
    if len(title) > 500:
        raise ValueError("Task title must be at most 500 characters.")


def validate_status(status: str) -> None:
    if status not in VALID_STATUSES:
        raise ValueError(
            f"Invalid status '{status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}."
        )


def validate_transition(current: str, target: str) -> None:
    if target not in LEGAL_TRANSITIONS[current]:
        raise ValueError(
            f"Cannot transition from '{current}' to '{target}'. "
            f"Allowed next statuses: {LEGAL_TRANSITIONS[current] or 'none (terminal state)'}."
        )
