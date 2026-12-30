"""Paths mounted by this service. Do not copy prefixes from a sibling service."""

API_PREFIX = "/api/v1"


def health() -> str:
    return "/health"


def projects() -> str:
    return f"{API_PREFIX}/projects"


def audit_entries() -> str:
    return f"{API_PREFIX}/audit-entries"
