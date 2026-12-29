# Tests — projcat-api

Two layers, kept separate (`testing-verify-flows.mdc`):

| Layer | What | Command | Needs |
|-------|------|---------|-------|
| Static check | black, ruff, pyright (strict), import-linter layers | `make check` | `.venv` |
| Unit (pytest, in-process) | startup, error envelope, auth middleware, postgres service lifecycle | `make test` | `.venv`, no database |
| Live verify | contract/smoke against a **running** API | `.venv/bin/python -m tests.verify.<module>` | running API, `tests/config.yaml` |

`make test` ignores `tests/debug/`, `tests/verify/` and `tests/e2e/`. `tests/_helpers/` is not a test
package. CI (`.github/workflows/ci.yml`, job `ci`) runs `make setup`, `make check`, `make test`;
live verify is **not** run in CI.

## Setup

```bash
make setup            # once after cloning: .venv, poetry install, pre-commit hooks
make check            # format, lint, types, layers
make test             # unit tests
```

`make check` rewrites files (black, `ruff --fix`). CI fails if it leaves a diff.

## Run the API locally (for live verify)

The app reads `APP_*` environment variables (or a `.env` file) and fails at startup if a required
value is missing or the key file is not an RSA public PEM:

| Variable | Meaning |
|----------|---------|
| `APP_ENVIRONMENT` | e.g. `local` |
| `APP_DATABASE_URL` | `postgresql+asyncpg://user:pass@host/db` (must be reachable at startup) |
| `APP_JWT_PUBLIC_KEY_PATH` | RS256 public key PEM used to verify tokens |
| `APP_LOG_FORMAT` | `text` (default) or `json` |

```bash
.venv/bin/python -m src.main
```

## Live verify

Config lives in `tests/config.yaml` (gitignored): copy `tests/config.yaml.example` and edit.
Verify scripts read this file, not `.env`. Overrides: `PROJCAT_API_BASE_URL`,
`PROJCAT_IDENTITIES_PATH`, `PROJCAT_TESTS_CONFIG`.

```bash
.venv/bin/python -m tests.verify.verify_access
```

Exit 0 only if every probe passes. It prints one `PASS:`/`FAIL:` line per probe.

### Identity classes live runs need

| Class | Needed by | Source |
|-------|-----------|--------|
| anonymous (no token) | `verify_access` | none |
| tampered token (valid shape, bad signature) | `verify_access` | synthetic, built by `tests/_helpers/tokens.py` |
| real SSO-issued token | W1 onward | org SSO; acquisition added in W1 after premise D-1 is verified |

`verify_access` writes no data and reads no data; synthetic tokens only.

## Feature map

| Capability | Live verify | Unit coverage |
|------------|-------------|---------------|
| CAP-02 (REQ-08) unauthenticated / tampered denied, no data | `tests.verify.verify_access` | `tests/unit/auth/test_auth_middleware.py` (expired, wrong key, `alg` confusion, unsigned, no `user_id`, `user_id`-only context) |
| Startup, health, error envelope | — | `tests/unit/test_app_startup.py` |
| Session foundation (REQ-37) | — | `tests/unit/infra/test_postgres_service.py` |
| Probe logic of `verify_access` | — | `tests/unit/test_verify_access_probes.py` |

Unit tests own expired-token and `user_id`-only assertions; verify owns the no-token and
tampered-token calls against a running API.

## Migrations

Revisions are created only with `./scripts/create_postgres_migration.sh "description"`
(Alembic autogenerate). Applying them (`./scripts/run_postgres_migration.sh head`) is human-owned.
