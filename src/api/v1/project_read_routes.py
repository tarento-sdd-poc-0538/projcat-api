"""Project record read and list. Responses are built only from tier-projected models."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from src.api.v1.dependencies import get_auth_context, get_project_read_service
from src.business_services.project_read_service import ProjectReadService
from src.models.auth_models import AuthContext

project_read_router = APIRouter(prefix="/projects", tags=["projects"])


@project_read_router.get("")
async def list_projects(
    auth: Annotated[AuthContext, Depends(get_auth_context)],
    service: Annotated[ProjectReadService, Depends(get_project_read_service)],
    limit: Annotated[int, Query(ge=1, le=200, description="Page size")] = 50,
    offset: Annotated[int, Query(ge=0, description="Rows to skip")] = 0,
) -> JSONResponse:
    page = await service.list_projects(auth.user_id, limit=limit, offset=offset)
    return JSONResponse(content=page.model_dump(mode="json"))


@project_read_router.get("/{project_id}")
async def read_project(
    project_id: uuid.UUID,
    auth: Annotated[AuthContext, Depends(get_auth_context)],
    service: Annotated[ProjectReadService, Depends(get_project_read_service)],
) -> JSONResponse:
    result = await service.read_project(auth.user_id, project_id)
    return JSONResponse(
        content=result.project.model_dump(mode="json"),
        headers={"ETag": f'"{result.version}"'},
    )
