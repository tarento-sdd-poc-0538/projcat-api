# Tests — projcat-api

Two layers, kept separate (`testing-verify-flows.mdc`):

| Layer | What | Command | Needs |
|-------|------|---------|-------|
| Static check | black, ruff, pyright (strict), import-linter layers | `make check` | `.venv` |
| Unit (pytest, in-process) | startup, error envelope, auth middleware, postgres lifecycle, directory, entitlement, tier projection, routes, repositories | `make test` | `.venv`; no database (Postgres-only cases skip, see below) |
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
| `APP_DIRECTORY_USERS_PATH` | JSON users file, the POC stand-in for the SSO/directory (D-1): `employed`, `is_admin`; e.g. `tests/fixtures/cap-02-access/directory_users.example.json` |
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

### Postgres-only unit cases

Repository and audit append-only cases run only when `PROJCAT_TEST_DATABASE_URL`
(`postgresql+asyncpg://...`) points at a reachable database; each test uses a throw-away schema.
Without it they skip and `make test` stays green.

### POC stand-in for SSO tokens (D-1)

The real SSO is not used (deferred by POC decision). Generate a key pair once, point the API at
the public key and the verify scripts at the private key:

```bash
mkdir -p ~/.projcat-poc && openssl genrsa -out ~/.projcat-poc/signing_private.pem 2048
openssl rsa -in ~/.projcat-poc/signing_private.pem -pubout -out ~/.projcat-poc/signing_public.pem
# API:   APP_JWT_PUBLIC_KEY_PATH=~/.projcat-poc/signing_public.pem (expand ~ yourself)
# tests: auth.signing_key_path in tests/config.yaml
```

### Identity classes live runs need

| Class | Needed by | Source |
|-------|-----------|--------|
| anonymous (no token) | `verify_access` | none |
| tampered token (valid shape, bad signature) | `verify_access` | synthetic, `tests/_helpers/tokens.py` |
| Basic-only employee `emp-basic` | `verify_access` | directory users file; token signed with the POC key |
| member `emp-member` | `verify_access` | directory users file; membership seeded by `seed_projects.json` |
| admin `emp-admin` (`is_admin: true`) | `verify_access` (audit read) | directory users file |
| exited `emp-exited` (`employed: false`) | `verify_access` | directory users file (stand-in, not a real exited identity) |

### What a live W1 run needs

Postgres migrated to head (human: `./scripts/run_postgres_migration.sh head`), the API running
against it with `APP_DIRECTORY_USERS_PATH` and the matching public key, and `tests/config.yaml`
with `auth` and `seed` (the script seeds `SMOKE-` projects through the repositories and removes
them afterwards; the seeded audit row is append-only and stays). It prints one `PASS:`/`FAIL:`
line per probe. Look-at after the run: the `audit_log` rows for the seeded change (actor, time,
event type, project). Stop condition: any Team or Commercial content in a Basic-only response.

## Feature map

| Capability | Live verify | Unit coverage |
|------------|-------------|---------------|
| CAP-02 (REQ-08) unauthenticated / tampered denied, no data | `tests.verify.verify_access` | `tests/unit/auth/test_auth_middleware.py` (expired, wrong key, `alg` confusion, unsigned, no `user_id`, `user_id`-only context) |
| Startup, health, error envelope | — | `tests/unit/test_app_startup.py` |
| Session foundation (REQ-37) | — | `tests/unit/infra/test_postgres_service.py` |
| Probe logic of `verify_access` | — | `tests/unit/test_verify_access_probes.py` (W0 probes and W1 tier scenarios against the real app, both pass and leak-detected) |
| CAP-02 (REQ-06, 07) tier on record and list; member vs non-member; membership change next request | `tests.verify.verify_access` | `tests/unit/api/test_project_read_routes.py` |
| Entitlement matrix (REQ-06, 07, 33) | — | `tests/unit/business_services/test_entitlement_matrix.py` |
| Tier projection, masking, route coverage, no admin-grant route (REQ-06, 23, 33) | — | `test_tier_projection.py`, `tests/unit/api/test_route_projection_coverage.py` |
| Directory fail-closed, memo, contract (REQ-07, 08) | exited identity probe | `tests/unit/infra/test_directory_client_service.py`, `test_directory_contract.py` |
| Audit and denial (REQ-37, 38) | admin audit read | `tests/unit/database/test_audit_denial_repositories.py`, `tests/unit/api/test_audit_routes.py` |
| Repositories (REQ-06, 36) | — | `tests/unit/database/test_project_repository.py` |

Unit tests own expired-token and `user_id`-only assertions; verify owns the no-token and
tampered-token calls against a running API.

## Migrations

Revisions are created only with `./scripts/create_postgres_migration.sh "description"`
(Alembic autogenerate). Applying them (`./scripts/run_postgres_migration.sh head`) is human-owned.
