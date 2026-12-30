# projcat-api
Project Catalogue backend API and system of record

## Setup, check, test

```bash
make setup   # once: .venv (Python 3.12), Poetry deps, pre-commit hooks
make check   # black, ruff, pyright (strict), import-linter layers
make test    # unit tests (in-process, no database)
```

## Run

Required environment (or `.env`): `APP_ENVIRONMENT`, `APP_DATABASE_URL`
(`postgresql+asyncpg://...`, must be reachable at startup) and `APP_JWT_PUBLIC_KEY_PATH`
(RS256 public key PEM) and `APP_DIRECTORY_USERS_PATH` (JSON file of directory users: the POC
stand-in for the SSO/directory, see `tests/fixtures/cap-02-access/directory_users.example.json`).
The process fails at startup if any is missing, the key is not RSA, or the users file is unreadable.

```bash
.venv/bin/python -m src.main
```

## Live verify

```bash
.venv/bin/python -m tests.verify.verify_access
```

Needs a running API and `tests/config.yaml` (copy from `tests/config.yaml.example`). See
[`tests/README.md`](tests/README.md).

## Authentication

Every route except `GET /health` requires `Authorization: Bearer <RS256 JWT>` with an `exp` and a
`user_id` claim; the caller must also be a current employee in the directory (checked on every
request). Anything else is `401` with
`{"error": {"code": "UNAUTHORIZED", "message": "..."}}` and no data.

**Single-tenant deviation (TDD 3.7):** only `user_id` is consumed from the token. `tenant_id` and
`role` are never read.

## Migrations

Create: `./scripts/create_postgres_migration.sh "description"` (Alembic autogenerate).
Apply (human-owned): `./scripts/run_postgres_migration.sh head`.

## Docs

Specs, ADRs and as-built status: [`docs/specification/`](docs/specification/README.md).
