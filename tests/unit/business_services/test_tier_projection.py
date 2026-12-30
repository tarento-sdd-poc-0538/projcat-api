"""Tier models and projection: exact field sets, absent-not-null, masking, per-row tiers."""

import json
import uuid
from datetime import UTC, date, datetime

import pytest

from src.business_services.tier_projection_service import TierProjectionService
from src.models.project_models import (
    BasicProject,
    CommercialProject,
    MemberDetail,
    ProjectDetail,
    ProjectStatusType,
    TeamProject,
    TierType,
)

_REAL_CLIENT = "Realco Industries"
_DESCRIPTOR = "A large industrial client"

BASIC_FIELDS = {
    "id",
    "name",
    "client",
    "is_confidential",
    "domains",
    "industry",
    "tech_stack",
    "start_date",
    "start_date_marker",
    "status",
    "owner_id",
    "planned_end_date",
    "actual_end_date",
    "actual_end_date_marker",
    "last_confirmed_on",
    "reusable_as_reference",
}
TEAM_ONLY_FIELDS = {
    "client_name",
    "members",
    "architecture_summary",
    "last_edited_by",
    "last_edited_at",
}
COMMERCIAL_ONLY_FIELDS = {
    "contract_type",
    "contract_value_band",
    "billing_model",
    "commercial_contact",
}


def _detail(*, confidential: bool = False, descriptor: str | None = _DESCRIPTOR) -> ProjectDetail:
    return ProjectDetail(
        id=uuid.uuid4(),
        name="SMOKE-Orion",
        client_name=_REAL_CLIENT,
        client_descriptor=descriptor,
        is_confidential=confidential,
        domains=["manufacturing"],
        industry="industrial",
        tech_stack=["python"],
        start_date=date(2025, 3, 1),
        status=ProjectStatusType.ACTIVE,
        owner_id="emp-owner",
        planned_end_date=date(2026, 9, 1),
        architecture_summary="TEAM-SECRET architecture",
        contract_type="fixed-price",
        contract_value_band="COMMERCIAL-SECRET band",
        billing_model="milestone",
        commercial_contact="COMMERCIAL-SECRET contact",
        last_edited_by="emp-owner",
        last_edited_at=datetime(2026, 1, 1, tzinfo=UTC),
        members=[MemberDetail(user_id="emp-m", role="dev", started_on=date(2025, 3, 2))],
    )


def _keys(model: BasicProject) -> set[str]:
    return set(model.model_dump(mode="json").keys())


def test_each_tier_type_has_exactly_its_field_set() -> None:
    assert set(BasicProject.model_fields) == BASIC_FIELDS
    assert set(TeamProject.model_fields) == BASIC_FIELDS | TEAM_ONLY_FIELDS
    assert set(CommercialProject.model_fields) == (
        BASIC_FIELDS | TEAM_ONLY_FIELDS | COMMERCIAL_ONLY_FIELDS
    )


@pytest.mark.parametrize(
    ("tier", "model_type", "expected"),
    [
        (TierType.BASIC, BasicProject, BASIC_FIELDS),
        (TierType.TEAM, TeamProject, BASIC_FIELDS | TEAM_ONLY_FIELDS),
        (
            TierType.COMMERCIAL,
            CommercialProject,
            BASIC_FIELDS | TEAM_ONLY_FIELDS | COMMERCIAL_ONLY_FIELDS,
        ),
    ],
)
def test_projection_returns_exactly_the_type_and_fields_for_the_tier(
    tier: TierType, model_type: type[BasicProject], expected: set[str]
) -> None:
    result = TierProjectionService().project(_detail(), tier)
    assert type(result) is model_type
    assert _keys(result) == expected


def test_higher_tier_fields_are_absent_not_null() -> None:
    dumped = TierProjectionService().project(_detail(), TierType.BASIC).model_dump(mode="json")
    for field in TEAM_ONLY_FIELDS | COMMERCIAL_ONLY_FIELDS:
        assert field not in dumped
    team = TierProjectionService().project(_detail(), TierType.TEAM).model_dump(mode="json")
    for field in COMMERCIAL_ONLY_FIELDS:
        assert field not in team


def test_basic_json_contains_no_team_or_commercial_content() -> None:
    body = TierProjectionService().project(_detail(), TierType.BASIC).model_dump_json()
    assert "TEAM-SECRET" not in body and "COMMERCIAL-SECRET" not in body
    team_body = TierProjectionService().project(_detail(), TierType.TEAM).model_dump_json()
    assert "TEAM-SECRET" in team_body and "COMMERCIAL-SECRET" not in team_body


def test_confidential_project_shows_descriptor_and_never_the_real_name_at_basic() -> None:
    result = TierProjectionService().project(_detail(confidential=True), TierType.BASIC)
    assert result.client == _DESCRIPTOR
    assert _REAL_CLIENT not in json.dumps(result.model_dump(mode="json"))


def test_confidential_project_real_name_is_team_tier() -> None:
    result = TierProjectionService().project(_detail(confidential=True), TierType.TEAM)
    assert isinstance(result, TeamProject)
    assert result.client == _DESCRIPTOR and result.client_name == _REAL_CLIENT


def test_non_confidential_project_shows_the_client_name() -> None:
    result = TierProjectionService().project(_detail(), TierType.BASIC)
    assert result.client == _REAL_CLIENT


def test_confidential_without_descriptor_never_falls_back_to_the_real_name() -> None:
    result = TierProjectionService().project(
        _detail(confidential=True, descriptor=None), TierType.BASIC
    )
    assert _REAL_CLIENT not in json.dumps(result.model_dump(mode="json"))


def test_list_variant_projects_each_row_with_its_own_tier() -> None:
    a, b = _detail(), _detail()
    rows = TierProjectionService().project_many(
        [a, b], {a.id: TierType.BASIC, b.id: TierType.COMMERCIAL}
    )
    assert [type(r) for r in rows] == [BasicProject, CommercialProject]
