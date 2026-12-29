"""Declarative base and metadata registry for ORM tables."""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

postgres_metadata = MetaData()


class Base(DeclarativeBase):
    metadata = postgres_metadata
