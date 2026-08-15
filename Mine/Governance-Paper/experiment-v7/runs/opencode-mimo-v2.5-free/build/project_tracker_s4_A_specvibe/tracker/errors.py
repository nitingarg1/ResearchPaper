class TrackerError(Exception):
    pass


class InvalidArgument(TrackerError):
    pass


class NotFoundError(TrackerError):
    pass


class PermissionError(TrackerError):
    pass


class DuplicateError(TrackerError):
    pass


class InvalidTransition(TrackerError):
    pass
