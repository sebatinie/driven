"""Custom exception hierarchy. The HTTP status is decided by the BASE class, so the
view only needs two handlers (NotFoundError -> 404, BadRequestError -> 400)."""


class ServiceError(Exception):
    """Root of all expected, business-level errors."""


class NotFoundError(ServiceError):
    """-> HTTP 404"""


class BadRequestError(ServiceError):
    """-> HTTP 400"""


class UserNotFoundError(NotFoundError):
    pass


class ProfileNotFoundError(NotFoundError):
    pass


class SettingsNotFoundError(NotFoundError):
    pass


class ProfileValidationError(BadRequestError):
    pass


class SettingsUpdateError(BadRequestError):
    pass
