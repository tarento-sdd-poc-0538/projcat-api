"""Directory failures. Callers treat these as a denial (fail closed, Q-02)."""

from http import HTTPStatus

from src.exceptions.base_exceptions import BaseAppException


class DirectoryUnavailableError(BaseAppException):
    code = "DIRECTORY_UNAVAILABLE"
    status_code = HTTPStatus.SERVICE_UNAVAILABLE
