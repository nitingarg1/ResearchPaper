from tracker.validation import validate_non_empty_string
from tracker.exceptions import TransitionError


VALID_STATUSES = {"todo", "in_progress", "done"}

LEGAL_TRANSITIONS = {
    "todo": {"in_progress"},
    "in_progress": {"done", "todo"},
    "done": {"todo"},
}


def validate_task_title(title: str) -> str:
    return validate_non_empty_string(title, "Task title")


def validate_status(status: str) -> str:
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {status!r}. Must be one of {VALID_STATUSES}")
    return status


def validate_transition(current: str, new: str) -> None:
    if current == new:
        return
    allowed = LEGAL_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise TransitionError(
            f"Cannot transition from {current!r} to {new!r}"
        )
