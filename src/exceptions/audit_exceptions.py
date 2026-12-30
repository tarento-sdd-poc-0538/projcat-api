"""Audit failures. An audited operation that cannot write its entry must not commit (REQ-37)."""

from http import HTTPStatus

from src.exceptions.base_exceptions import BaseAppException


class AuditWriteError(BaseAppException):
    code = "AUDIT_WRITE_FAILED"
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
