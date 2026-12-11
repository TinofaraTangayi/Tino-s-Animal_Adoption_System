class PawCareError(Exception):
    """Base exception for expected application errors."""


class ValidationError(PawCareError):
    """Raised when supplied data is invalid."""


class AuthenticationError(PawCareError):
    """Raised when login credentials are invalid."""


class PermissionDenied(PawCareError):
    """Raised when a user is not allowed to perform an action."""


class NotFoundError(PawCareError):
    """Raised when a requested record does not exist."""


class ConflictError(PawCareError):
    """Raised when an operation conflicts with current system data."""
