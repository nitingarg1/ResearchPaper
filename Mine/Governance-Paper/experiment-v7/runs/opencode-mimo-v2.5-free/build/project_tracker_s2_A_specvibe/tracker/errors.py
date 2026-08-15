class TrackerError(Exception):
    pass


class EntityNotFoundError(LookupError, TrackerError):
    pass


class ValidationError(ValueError, TrackerError):
    pass


class PermissionDeniedError(PermissionError, TrackerError):
    pass
