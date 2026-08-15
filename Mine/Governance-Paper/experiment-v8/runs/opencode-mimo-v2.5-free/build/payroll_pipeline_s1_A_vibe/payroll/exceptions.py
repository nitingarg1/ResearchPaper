class PayrollError(Exception):
    """Base exception for payroll operations."""


class ValidationError(PayrollError):
    """Raised when input data fails validation."""


class EmployeeNotFoundError(PayrollError):
    """Raised when an employee ID does not exist."""


class DuplicateEmployeeError(PayrollError):
    """Raised when attempting to add a duplicate employee."""
