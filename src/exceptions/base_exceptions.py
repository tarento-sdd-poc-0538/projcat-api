"""Typed application exceptions rendered as the standard error envelope."""

from http import HTTPStatus


class BaseAppException(Exception):
    """Base for all expected application errors. Subclasses fix the code and status."""

    code: str = "INTERNAL_ERROR"
    status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class UnauthorizedError(BaseAppException):
    code = "UNAUTHORIZED"
    status_code = HTTPStatus.UNAUTHORIZED


class ForbiddenError(BaseAppException):
    code = "FORBIDDEN"
    status_code = HTTPStatus.FORBIDDEN


class NotFoundError(BaseAppException):
    code = "NOT_FOUND"
    status_code = HTTPStatus.NOT_FOUND
