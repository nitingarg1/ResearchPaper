class TrackerError(Exception):
    """Base exception for tracker errors."""
    pass


class ValidationError(TrackerError):
    """Raised when validation fails."""
    pass


class PermissionError(TrackerError):
    """Raised when a permission check fails."""
    pass


class NotFoundError(TrackerError):
    """Raised when an entity is not found."""
    pass


class InvalidTransitionError(TrackerError):
    """Raised when an invalid status transition is attempted."""
    pass


class ReferentialIntegrityError(TrackerError):
    """Raised when referential integrity is violated."""
    pass