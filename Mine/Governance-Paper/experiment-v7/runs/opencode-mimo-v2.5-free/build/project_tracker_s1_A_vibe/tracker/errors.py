class TrackerError(Exception):
    """Base exception for all tracker errors."""


class NotFoundError(TrackerError):
    """Raised when a referenced entity does not exist."""


class PermissionError(TrackerError):
    """Raised when an operation is not allowed for the given user."""


class ValidationError(TrackerError):
    """Raised when input fails validation."""


class IllegalTransitionError(TrackerError):
    """Raised when a status transition is not allowed."""


class ReferentialIntegrityError(TrackerError):
    """Raised when an operation violates referential integrity constraints."""
