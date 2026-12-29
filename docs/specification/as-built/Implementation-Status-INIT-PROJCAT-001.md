# As-built: INIT-PROJCAT-001

Spec: [`../product/INIT-PROJCAT-001.md`](../product/INIT-PROJCAT-001.md). Plan:
[`../reports/Implementation-Plan-INIT-PROJCAT-001.md`](../reports/Implementation-Plan-INIT-PROJCAT-001.md).

## W0 — Scaffold, toolchain and authenticated edge

Status: code complete on the wave branch; **not yet human-accepted** (live verify
`tests.verify.verify_access` has not been run; acceptance is the `wave-accepted` label).

### Live

| Capability | REQ / CAP | Behaviour | Verification |
|------------|-----------|-----------|--------------|
| Toolchain | REQ-08 (scaffold) | Python 3.12, Poetry, black, ruff, pyright strict, import-linter layers, pre-commit, `make setup/check/test` | `make check`, `make test`; CI job `ci` |
| App skeleton | REQ-08 | `create_app()` composition root, DI (`injector`), loguru logging, standard error envelope, `GET /health` | `tests/unit/test_app_startup.py` |
| Authenticated edge | REQ-08, CAP-02 | Every route except `/health` requires a valid RS256 bearer token with `exp` and `user_id`; otherwise `401` envelope `UNAUTHORIZED` with no data. Unknown paths are also `401`. API docs/OpenAPI routes are not mounted | `tests/unit/auth/test_auth_middleware.py`; live: `tests/verify/verify_access.py` (not yet run) |
| Postgres session foundation | REQ-37 | `PostgresService` opens the pool at startup (typed `PostgresConnectionError` if unreachable); `get_session_factory()` yields one transactional session a caller can span across business and audit writes (ADR-004) | `tests/unit/infra/test_postgres_service.py` (fake engine; no live Postgres) |
| Migration scripts | REQ-37 | Alembic env + `create_postgres_migration.sh` (autogenerate) and `run_postgres_migration.sh` (human-owned) | script presence/executable test only; no ORM tables, so no revision exists |

### Deviations and notes

- **Single-tenant token (TDD 3.7, FF-06):** only `user_id` is consumed from the token.
  `AuthContext.tenant_id` and `role` exist for platform-contract parity, are never populated, and
  no code path reads them (asserted by unit tests).
- **Token claim:** the user id is read from the `user_id` claim. The plan does not name the claim;
  confirm against the real SSO token in W1 (premise D-1).
- DI container file is `src/di/dependency_container.py` (per `dependency-injection.mdc`), not
  `src/di/container.py` as listed in the plan (pre-implement O-2).
- No CORS middleware: no origin requirement exists in the spec yet.

### Deferred

| Item | Wave |
|------|------|
| Verifying SSO issues RS256 tokens verifiable with a static key (D-1); real token acquisition in `tests/_helpers/tokens.py` | W1 |
| Directory/entitlement checks, tier projection, audit tables | W1 |
| All project, team, ownership, search and freshness behaviour | W2–W7 |
| Live run of `verify_access` against a running API | human, at `wave-acceptance` |

## Testing harness

Profile `python-backend`. Details: [`tests/README.md`](../../../tests/README.md).

| Layer | Command | In CI |
|-------|---------|-------|
| Static check | `make check` | yes |
| Unit | `make test` | yes |
| Live verify | `.venv/bin/python -m tests.verify.verify_access` | no (needs running stack) |
