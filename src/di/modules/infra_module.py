"""Infra service bindings."""

from injector import Binder, Module, singleton

from src.infra_services.directory_client_service import DirectoryClientService
from src.infra_services.postgres_service import PostgresService


class InfraModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(PostgresService, scope=singleton)
        binder.bind(DirectoryClientService, scope=singleton)
