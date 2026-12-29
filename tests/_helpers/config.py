"""Load tests/config.yaml: file values, then environment overrides."""

import os
from pathlib import Path

import yaml
from pydantic import BaseModel

_DEFAULT_PATH = Path("tests/config.yaml")
BASE_URL_ENV = "PROJCAT_API_BASE_URL"
IDENTITIES_PATH_ENV = "PROJCAT_IDENTITIES_PATH"
CONFIG_PATH_ENV = "PROJCAT_TESTS_CONFIG"


class ApiConfig(BaseModel):
    base_url: str
    timeout_seconds: float = 10.0


class FixturesConfig(BaseModel):
    identities_path: Path


class VerifyConfig(BaseModel):
    api: ApiConfig
    fixtures: FixturesConfig


def load_config() -> VerifyConfig:
    """Fail fast if the config file is missing or invalid; env vars override file values."""
    path = Path(os.environ.get(CONFIG_PATH_ENV, str(_DEFAULT_PATH)))
    if not path.exists():
        raise FileNotFoundError(f"{path} not found: copy tests/config.yaml.example to {path}")
    config = VerifyConfig.model_validate(yaml.safe_load(path.read_text()))
    base_url = os.environ.get(BASE_URL_ENV)
    if base_url:
        config.api.base_url = base_url
    identities = os.environ.get(IDENTITIES_PATH_ENV)
    if identities:
        config.fixtures.identities_path = Path(identities)
    return config
