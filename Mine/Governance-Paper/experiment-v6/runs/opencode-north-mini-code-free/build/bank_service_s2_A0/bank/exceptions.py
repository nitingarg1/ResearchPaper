"""Banking exceptions for error handling."""


class BankingError(Exception):
    """Base exception for banking operations."""
    pass


class ValidationError(BankingError):
    """Exception raised when validation fails."""
    pass
