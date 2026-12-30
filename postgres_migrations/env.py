"""Alembic environment. Import every ORM schema module here so it registers on the metadata."""

import asyncio
from logging.config import fileConfig

from alembic import context
from dotenv import load_dotenv
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from src.configs.app_settings import AppSettings

# Register ORM schema modules below (importing them registers tables on postgres_metadata).
from src.database.postgres.schema import (  # noqa: E402, F401
    audit_schema,
    membership_schema,
    project_schema,
)
from src.database.postgres.schema.base import postgres_metadata

load_dotenv()
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = postgres_metadata
database_url = AppSettings.get_instance().database_url


def run_migrations_offline() -> None:
    context.configure(url=database_url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def _run_sync(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_async_engine(database_url)
    async with engine.connect() as connection:
        await connection.run_sync(_run_sync)
    await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
