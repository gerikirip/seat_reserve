class AppError(Exception):
    """Base class for application/domain errors."""


class NotFoundError(AppError):
    """Raised when an antity ID does not exist."""


class ValidationError(AppError):
    """Raised for invalid business input (times, office hours, inactive seat)."""


class DuplicateEmailError(AppError):
    """Raised when creating a user with an email that already exists."""


class SeatNotAvailableError(AppError):
    """Raised when a seat is already booked for the requested time range."""
