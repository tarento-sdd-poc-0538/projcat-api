"""Composition root: `create_app()` wires DI, logging, middleware and routers."""

from collections.abc import AsyncGenerator, Sequence
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from injector import Module

from src.api.health_routes import health_router
from src.api.v1 import api_router
from src.common.auth.auth_middleware import AuthConfig, AuthMiddleware
from src.common.correlation_middleware import CorrelationMiddleware
from src.configs.app_settings import AppSettings
from src.di.dependency_container import (
    close_all_services,
    configure_container,
    initialize_all_services,
)
from src.exceptions.base_exceptions import BaseAppException
from src.logging.setup_logging import get_logger
from src.models.error_models import ErrorBody, ErrorEnvelope

logger = get_logger()

# Only mounted paths. Everything else requires a verified token.
_PUBLIC_PATHS = ("/health",)


async def _handle_app_exception(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, BaseAppException):
        raise exc
    envelope = ErrorEnvelope(error=ErrorBody(code=exc.code, message=exc.message))
    return JSONResponse(status_code=exc.status_code, content=envelope.model_dump(mode="json"))


def create_app(extra_modules: Sequence[Module] = ()) -> FastAPI:
    settings = AppSettings.get_instance()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
        configure_container(extra_modules)
        await initialize_all_services()
        logger.info("Service started", service=settings.service_name)
        try:
            yield
        finally:
            await close_all_services()

    app = FastAPI(
        title=settings.service_name,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    auth_config = AuthConfig.from_key_path(settings.jwt_public_key_path, public_paths=_PUBLIC_PATHS)
    # Added first = innermost; correlation stays outermost so denials are logged with an id.
    app.add_middleware(AuthMiddleware, config=auth_config)
    app.add_middleware(CorrelationMiddleware)
    app.add_exception_handler(BaseAppException, _handle_app_exception)
    app.include_router(health_router)
    app.include_router(api_router)
    return app
