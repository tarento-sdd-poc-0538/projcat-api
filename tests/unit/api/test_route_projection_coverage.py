"""Merge-gating tier-leak guard (TDD 5, FF-09).

* Every `/api/v1` route must be classified below. A route nobody classified fails the build, so a
  project-returning route cannot be added without going through the tier projection.
* `src.api` must not reference the full-detail models; only `tier_projection_service` may build
  tier models (checked on the syntax tree because both live in one module, see as-built notes).
* No route may grant or remove admin rights (REQ-33).
"""

import ast
from collections.abc import Iterable
from pathlib import Path
from typing import Protocol, cast

from fastapi import FastAPI
from fastapi.routing import APIRoute

from tests.conftest import build_app

API_PREFIX = "/api/v1"

# (METHOD, path) -> classification. "projected": returns project data through the tier projection.
# "no_project_data": returns no project field. Routes are added here by the TASK that creates them.
PROJECTED: set[tuple[str, str]] = {
    ("GET", f"{API_PREFIX}/projects"),
    ("GET", f"{API_PREFIX}/projects/{{project_id}}"),
}
NO_PROJECT_DATA: set[tuple[str, str]] = {("GET", f"{API_PREFIX}/audit-entries")}

_FULL_DETAIL_NAMES = {"ProjectDetail", "MemberDetail"}
_TIER_MODEL_NAMES = {"BasicProject", "TeamProject", "CommercialProject"}
_ADMIN_RIGHTS_WORDS = ("grant", "revoke", "promote", "demote", "rights", "role")


class _RouteContext(Protocol):
    @property
    def path(self) -> str: ...

    @property
    def methods(self) -> set[str] | None: ...


def _routes(app: FastAPI) -> list[tuple[str, str]]:
    """Every (METHOD, path) under /api/v1, whichever way the router was included.

    FastAPI wraps included routers (`_IncludedRouter`), so `app.routes` alone returns nothing for
    them; the wrapper's public `effective_route_contexts()` is flattened here, and the OpenAPI
    schema is used as a second source. Both are merged so a route hidden from one is still seen.
    """
    found: set[tuple[str, str]] = set()
    for route in app.routes:
        if isinstance(route, APIRoute):
            found.update((m, route.path) for m in (route.methods or ()))
            continue
        contexts = getattr(route, "effective_route_contexts", None)
        if callable(contexts):
            for context in cast(Iterable[_RouteContext], contexts()):
                found.update((m, context.path) for m in (context.methods or ()))
    for path, operations in app.openapi()["paths"].items():
        found.update((method.upper(), path) for method in operations)
    return sorted((m, p) for m, p in found if p.startswith(API_PREFIX) and m != "HEAD")


def unclassified_routes(app: FastAPI) -> list[tuple[str, str]]:
    known = PROJECTED | NO_PROJECT_DATA
    return [r for r in _routes(app) if r not in known]


def admin_rights_routes(app: FastAPI) -> list[tuple[str, str]]:
    """Mutating routes that look like they grant or remove admin rights."""
    return [
        (method, path)
        for method, path in _routes(app)
        if method != "GET"
        and "admin" in path.lower()
        and any(word in path.lower() for word in _ADMIN_RIGHTS_WORDS)
    ]


def _python_files(root: str) -> list[Path]:
    return sorted(p for p in Path(root).rglob("*.py") if "__pycache__" not in p.parts)


def test_route_enumeration_sees_the_real_routes(app_env: Path) -> None:
    """Guards against a vacuous guard: every classified route must actually be found."""
    found = set(_routes(build_app()))
    assert (PROJECTED | NO_PROJECT_DATA) <= found
    assert found, "route enumeration returned nothing"


def test_every_registered_api_route_is_classified(app_env: Path) -> None:
    assert unclassified_routes(build_app()) == []


def test_an_unclassified_project_route_is_detected(app_env: Path) -> None:
    app = build_app()

    @app.get(f"{API_PREFIX}/rogue-projects", include_in_schema=False)
    async def rogue() -> dict[str, str]:
        return {"client_name": "leak"}

    assert ("GET", f"{API_PREFIX}/rogue-projects") in unclassified_routes(app)


def test_no_route_grants_or_removes_admin_rights(app_env: Path) -> None:
    assert admin_rights_routes(build_app()) == []


def test_an_admin_grant_route_would_be_detected(app_env: Path) -> None:
    app = build_app()

    @app.post(f"{API_PREFIX}/admin/grant")
    async def grant() -> dict[str, str]:
        return {}

    assert admin_rights_routes(app) == [("POST", f"{API_PREFIX}/admin/grant")]


def _imported_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names.update(alias.name for alias in node.names)
    return names


def test_api_package_never_imports_full_detail_models() -> None:
    offenders = [
        str(path) for path in _python_files("src/api") if _imported_names(path) & _FULL_DETAIL_NAMES
    ]
    assert offenders == []


def _constructed_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    called: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                called.add(func.id)
            elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                if func.value.id in _TIER_MODEL_NAMES:
                    called.add(func.value.id)  # e.g. BasicProject.model_validate(...)
    return called


def test_only_the_projection_service_constructs_tier_models() -> None:
    sole = Path("src/business_services/tier_projection_service.py")
    offenders = [
        str(path)
        for path in _python_files("src")
        if path != sole
        and path != Path("src/models/project_models.py")
        and _constructed_names(path) & _TIER_MODEL_NAMES
    ]
    assert offenders == []
    assert _constructed_names(sole) & _TIER_MODEL_NAMES == _TIER_MODEL_NAMES


def test_the_guard_flags_a_module_that_builds_a_tier_model(tmp_path: Path) -> None:
    rogue = tmp_path / "rogue.py"
    rogue.write_text("from src.models.project_models import BasicProject\nBasicProject()\n")
    assert _constructed_names(rogue) & _TIER_MODEL_NAMES == {"BasicProject"}
    importer = tmp_path / "importer.py"
    importer.write_text("from src.models.project_models import ProjectDetail\n")
    assert _imported_names(importer) & _FULL_DETAIL_NAMES == {"ProjectDetail"}
