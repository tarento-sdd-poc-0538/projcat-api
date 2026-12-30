"""One case per viewer x project cell of the spec access matrix, plus fail-closed behaviour."""

import uuid
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import pytest

from src.business_services.entitlement_service import EntitlementService
from src.exceptions.base_exceptions import UnauthorizedError
from src.exceptions.directory_exceptions import DirectoryUnavailableError
from src.infra_services.directory_client_service import DirectoryClientService, DirectorySource
from src.models.directory_models import DirectoryUser
from src.models.entitlement_models import CallerState
from src.models.project_models import MemberDetail, ProjectDetail, ProjectStatusType, TierType

_OWNER = "emp-owner"


def _caller(user_id: str, *, is_admin: bool = False, is_leadership: bool = False) -> CallerState:
    return CallerState(
        user_id=user_id, employed=True, is_admin=is_admin, is_leadership=is_leadership
    )


def _project(
    status: ProjectStatusType = ProjectStatusType.ACTIVE,
    members: Sequence[MemberDetail] = (),
    custodian_id: str | None = None,
) -> ProjectDetail:
    return ProjectDetail(
        id=uuid.uuid4(),
        name="SMOKE-P",
        client_name="Client",
        industry="commerce",
        status=status,
        owner_id=_OWNER,
        custodian_id=custodian_id,
        members=list(members),
    )


def _member(user_id: str, *, ended: bool = False, final: bool = False) -> MemberDetail:
    return MemberDetail(
        user_id=user_id,
        role="dev",
        started_on=date(2025, 1, 1),
        ended_on=date(2025, 6, 1) if ended else None,
        is_final_team=final,
    )


def _service(app_env: Path, directory: DirectoryClientService | None = None) -> EntitlementService:
    return EntitlementService(directory or DirectoryClientService())


def _tier(service: EntitlementService, caller: CallerState, project: ProjectDetail) -> TierType:
    return service.tier_for(caller, [project])[project.id]


def test_any_current_employee_gets_basic(app_env: Path) -> None:
    assert _tier(_service(app_env), _caller("emp-x"), _project()) is TierType.BASIC


def test_active_member_gets_team_on_active_project(app_env: Path) -> None:
    project = _project(members=[_member("emp-m")])
    assert _tier(_service(app_env), _caller("emp-m"), project) is TierType.TEAM


def test_rolled_off_member_drops_to_basic_on_active_project(app_env: Path) -> None:
    project = _project(members=[_member("emp-m", ended=True)])
    assert _tier(_service(app_env), _caller("emp-m"), project) is TierType.BASIC


def test_final_team_member_keeps_team_on_closed_project(app_env: Path) -> None:
    project = _project(ProjectStatusType.PAST, [_member("emp-f", ended=True, final=True)])
    assert _tier(_service(app_env), _caller("emp-f"), project) is TierType.TEAM


def test_non_final_member_loses_team_on_closed_project(app_env: Path) -> None:
    project = _project(ProjectStatusType.PAST, [_member("emp-m", ended=True, final=False)])
    assert _tier(_service(app_env), _caller("emp-m"), project) is TierType.BASIC


def test_member_of_two_projects_is_team_on_one_and_basic_on_the_other(app_env: Path) -> None:
    mine, other = _project(members=[_member("emp-m")]), _project()
    tiers = _service(app_env).tier_for(_caller("emp-m"), [mine, other])
    assert tiers == {mine.id: TierType.TEAM, other.id: TierType.BASIC}


def test_admin_gets_team_on_every_project_but_not_commercial(app_env: Path) -> None:
    admin = _caller("emp-admin", is_admin=True)
    for status in ProjectStatusType:
        assert _tier(_service(app_env), admin, _project(status)) is TierType.TEAM


def test_owner_gets_commercial(app_env: Path) -> None:
    assert _tier(_service(app_env), _caller(_OWNER), _project()) is TierType.COMMERCIAL


def test_custodian_gets_commercial(app_env: Path) -> None:
    project = _project(custodian_id="emp-cust")
    assert _tier(_service(app_env), _caller("emp-cust"), project) is TierType.COMMERCIAL


def test_admin_owner_without_leadership_is_team_until_approved(app_env: Path) -> None:
    service, project = _service(app_env), _project()
    admin_owner = _caller(_OWNER, is_admin=True)
    assert _tier(service, admin_owner, project) is TierType.TEAM
    approved = service.tier_for(admin_owner, [project], commercial_approved={project.id})
    assert approved[project.id] is TierType.COMMERCIAL


def test_admin_custodian_without_leadership_is_team_until_approved(app_env: Path) -> None:
    project = _project(custodian_id="emp-cust")
    caller = _caller("emp-cust", is_admin=True)
    service = _service(app_env)
    assert _tier(service, caller, project) is TierType.TEAM
    assert service.tier_for(caller, [project], {project.id})[project.id] is TierType.COMMERCIAL


def test_leadership_gets_commercial_on_every_project(app_env: Path) -> None:
    leader = _caller("emp-lead", is_leadership=True)
    for status in ProjectStatusType:
        assert _tier(_service(app_env), leader, _project(status)) is TierType.COMMERCIAL


def test_admin_who_is_also_leadership_is_treated_as_leadership(app_env: Path) -> None:
    both = _caller("emp-both", is_admin=True, is_leadership=True)
    assert _tier(_service(app_env), both, _project()) is TierType.COMMERCIAL


def test_membership_change_is_reflected_on_the_next_call(app_env: Path) -> None:
    service, caller = _service(app_env), _caller("emp-m")
    project = _project()
    assert _tier(service, caller, project) is TierType.BASIC
    joined = project.model_copy(update={"members": [_member("emp-m")]})
    assert _tier(service, caller, joined) is TierType.TEAM
    left = joined.model_copy(update={"members": [_member("emp-m", ended=True)]})
    assert _tier(service, caller, left) is TierType.BASIC


def test_exited_caller_never_reaches_a_tier(app_env: Path) -> None:
    exited = CallerState(user_id="emp-exited", employed=False)
    with pytest.raises(UnauthorizedError):
        _service(app_env).tier_for(exited, [_project()])


async def test_unknown_and_exited_callers_resolve_as_not_employed(app_env: Path) -> None:
    directory = DirectoryClientService()
    await directory.initialize()
    service = _service(app_env, directory)
    scope = service.open_directory_scope()
    assert (await service.resolve_caller(scope, "emp-exited")).employed is False
    assert (await service.resolve_caller(scope, "nobody")).employed is False
    admin = await service.resolve_caller(scope, "emp-admin")
    assert admin.employed is True and admin.is_admin is True


async def test_directory_failure_propagates_so_the_request_is_denied(app_env: Path) -> None:
    class _Down:
        async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
            if user_ids:
                raise OSError("down")
            return {}

    class _Directory(DirectoryClientService):
        def _build_source(self) -> DirectorySource:
            return _Down()

    directory = _Directory()
    await directory.initialize()
    service = EntitlementService(directory)
    with pytest.raises(DirectoryUnavailableError):
        await service.resolve_caller(service.open_directory_scope(), "emp-admin")
