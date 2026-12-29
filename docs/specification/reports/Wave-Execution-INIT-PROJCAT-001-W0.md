# Wave execution — INIT-PROJCAT-001 W0

| Field | Value |
|-------|-------|
| Initiative | INIT-PROJCAT-001 |
| Spec path | `docs/specification/product/INIT-PROJCAT-001.md` |
| Smoke command (human) | `.venv/bin/python -m tests.verify.verify_access` |
| Wave | W0 — Scaffold, toolchain and authenticated edge |
| Wave issue | https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4 (EPIC #3) |
| Wave head context | Bound by Forge/human: `feature/INIT-PROJCAT-001-w0-scaffold-edge` (local only; no remote head yet) |
| WorkManifest source | plan §9 (immutable intent — not mutated) |
| Outcome | pass |

Final runs on the wave tree: `make check` exit 0 (pyright strict `0 errors, 0 warnings`; import-linter
`Layered architecture - no cross-layer imports KEPT`); `make test` exit 0 (27 passed).

## Completed TASKS

| TASK | Implements | Declared files | Proof expected (manifest) | Observed (command / evidence) | Status |
|------|------------|----------------|---------------------------|-------------------------------|--------|
| TASK-W0-01 | REQ-08 | `pyproject.toml`, `Makefile`, `pyrightconfig.json`, `.importlinter`, `.pre-commit-config.yaml`, `scripts/setup_dev.sh`, `.gitignore` | `make check && make test` exit 0; layer contract KEPT | `make check` exit 0, contract KEPT. `make test` collected no tests at this point (pytest exit 5), so it was proven with a temporary probe test (deleted) — exit 0; real tests arrived with TASK-W0-02. `git check-ignore tests/config.yaml` → ignored. Venv built by `make setup` (`scripts/setup_dev.sh`) | green |
| TASK-W0-02 | REQ-08 | `src/main.py`, `src/app.py`, `src/configs/app_settings.py`, `src/logging/setup_logging.py`, `src/di/*`, `src/exceptions/base_exceptions.py`, `src/api/health_routes.py`, `tests/unit/test_app_startup.py` | `.venv/bin/pytest tests/unit/test_app_startup.py -q` exit 0 | `4 passed` (health 200 `{"status":"ok"}`; `BaseAppException` subclass → envelope with stable code; correlation id echoed; missing required settings fail at load). `make check` + `make test` exit 0 | green |
| TASK-W0-03 | REQ-08 | `src/common/auth/auth_middleware.py`, `src/models/auth_models.py`, `tests/unit/auth/test_auth_middleware.py`, `src/app.py` | `.venv/bin/pytest tests/unit/auth/test_auth_middleware.py -q` exit 0 | `14 passed`: no token, unknown route, bad signature, expired, no `exp`, no `user_id`, HS256-with-public-key (alg confusion), unsigned `alg=none`, malformed header → all `401` envelope `UNAUTHORIZED`; `/health` public; valid token → `user_id` only (`tenant_id`/`role` stay `None` even when in claims); source never references `tenant_id`/`role`; missing key file and non-RSA key fail at startup | green |
| TASK-W0-04 | REQ-37 | `src/infra_services/postgres_service.py`, `src/database/postgres/schema/base.py`, `postgres_migrations/env.py`, `alembic.ini`, `scripts/create_postgres_migration.sh`, `scripts/run_postgres_migration.sh`, `tests/unit/infra/test_postgres_service.py` | `.venv/bin/pytest tests/unit/infra/test_postgres_service.py -q && make check` exit 0 | `6 passed` (lifecycle open/close, typed `PostgresConnectionError` + engine disposed, one session spans business+audit writes and commits, rolls back on error, fail-fast before init, create script executable and contains `revision --autogenerate`); `make check` exit 0. `scripts/create_postgres_migration.sh` with no args → usage, exit 2. Not run: `run_postgres_migration.sh` (human-owned) and a real autogenerate (no ORM tables, no DB — pre-implement O-5) | green |
| TASK-W0-05 | REQ-08 | `.github/workflows/ci.yml`, `tests/README.md`, `tests/config.yaml.example`, `tests/_helpers/{config,http_client,tokens,api_paths}.py` | review: PE reviews ci.yml + README | Job `ci` runs `make setup`, `make check`, `git diff --exit-code` (formatters made no changes), `make test`; placeholder removed. README commands match Makefile and verify module. **Review proof — PE has not reviewed yet.** CI itself has not run (not pushed) | green (pending PE review) |
| TASK-W0-06 | REQ-08 | `tests/verify/verify_access.py`, `tests/fixtures/cap-02-access/identities.example.json` | `.venv/bin/python -m tests.verify.verify_access` exit 0 (human) | **Not run, by design.** Script and pack delivered. Its probe logic was proven in-process: `tests/unit/test_verify_access_probes.py` → `3 passed` (passes against the real edge; fails against a stub that returns data). Live evidence = `wave-accepted` on the tip | green (unit/check only) |
| TASK-W0-07 | REQ-08 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md`, `.../implementation-status.md`, `README.md` | review: docs match shipped behavior | Created/updated; rows state W0 is not yet human-accepted and the live verify has not been run. **Review proof — PE has not reviewed yet** | green (pending PE review) |

## Files touched beyond the declared `files[]` (scaffolding the declared files need)

| Path | Why |
|------|-----|
| `poetry.lock` | Produced by `poetry install`; committed per `python-tooling.mdc` |
| `src/__init__.py`, `src/*/__init__.py`, `tests/**/__init__.py` | Package markers so import-linter/pyright resolve `src.*` and `tests.*` |
| `src/models/error_models.py`, `src/models/health_models.py` | Models live only in `src/models/` (`pydantic-schemas.mdc`) |
| `src/infra_services/base_infra_service.py`, `src/business_services/base_business_service.py` | Lifecycle bases required by `dependency-injection.mdc` |
| `src/di/dependency_container.py`, `src/di/modules/{infra,business_services}_module.py` | O-2: rule filename and module split instead of plan's `src/di/container.py` |
| `src/common/correlation_middleware.py` | Request-id middleware per `architecture.mdc`/`logging-loguru.mdc` |
| `postgres_migrations/script.py.mako`, `postgres_migrations/versions/.gitkeep` | Alembic needs the template and `versions/` to create revisions |
| `tests/conftest.py`, `tests/unit/test_verify_access_probes.py` | Test key pair, fake database override (O-3), and probe-logic test |
| `.importlinter` layers | `(src.business_services)` and `(src.database.postgres.repository)` are optional until those layers exist |

## Decisions and deviations

- **O-2:** `src/di/dependency_container.py`, not `src/di/container.py`. Plan not edited.
- **Token claim:** user id read from the `user_id` claim. The plan does not name it; confirm against real SSO tokens in W1 (D-1).
- **Auth docs/OpenAPI routes are not mounted** so every mounted route except `/health` sits behind verification.
- **No CORS middleware:** no origin requirement in the spec; add when a client needs it.
- `tests/unit` existing in a new service is the plan's layout; `testpaths` stays `["tests"]`.
- `pre-commit` pins black `24.10.0` / ruff `v0.8.4`; the venv has newer black/ruff from Poetry. CI uses `make check`, not the pre-commit pins.
- **Unconfirmed contracts carried:** platform `AuthMiddleware` chassis was not available; implemented from the `architecture.mdc` text (RS256 PEM from `JWT_PUBLIC_KEY_PATH` via `APP_JWT_PUBLIC_KEY_PATH`, structured `UNAUTHORIZED` 401, fail-fast on bad key). Premise D-1 still unverified.

## Live verify (human — not claimed here)

- Planned script: `.venv/bin/python -m tests.verify.verify_access` under `tests/verify`
- Prove rungs: `CAP-02` (REQ-08). No `J-*` rung in W0
- Fixtures: `tests/fixtures/cap-02-access/identities.example.json`
- Look-ats: none — fully scriptable (exit code + PASS lines)
- Prerequisites: `make setup`; API running locally with Postgres and `APP_JWT_PUBLIC_KEY_PATH` set; `tests/config.yaml` copied from the example
- Stop condition: non-zero exit or any 2xx on an unauthenticated call → stop, do not start W1
- Agent created planned FILE + fixtures: **yes** — **did not** run smoke/sandbox or claim look-at success. Ack = label `wave-accepted` on the Draft PR tip (human only)

## Forge readiness

- After this hop: `commit_workspace` (code on bound `head_ref`; the remote head does not exist yet — Forge creates/publishes it)
- Next external-action: `open_draft_pr` / `wave-pr-action`
  - title: `[INIT-PROJCAT-001 W0] Scaffold, toolchain and authenticated edge`
  - body_path: `docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md` (carries Initiative, Spec path, Smoke command per `.github/pull_request_template.md`)
  - head_ref: `feature/INIT-PROJCAT-001-w0-scaffold-edge`
  - base_ref: `develop`

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: loop-spec
  outcome: pass
  artifact:
    path: docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W0
    wave_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4
    current_task: null
    completed_tasks:
      - TASK-W0-01
      - TASK-W0-02
      - TASK-W0-03
      - TASK-W0-04
      - TASK-W0-05
      - TASK-W0-06
      - TASK-W0-07
    implements: [REQ-08, REQ-37]
    commands:
      check_command: make check
      test_command: make test
    human_prove:
      verify_command: .venv/bin/python -m tests.verify.verify_access
      covers: [CAP-02, REQ-08]
      fixtures: [tests/fixtures/cap-02-access/identities.example.json]
      human_observations: []
    pe_review_pending: [TASK-W0-05, TASK-W0-07]
    observations_handled: [O-1, O-2, O-3, O-4, O-5, O-6, O-7]
  next_candidates:
    - wave-pr-action
  human_checkpoint: false
  external_action: true
  forge:
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w0-scaffold-edge
      message: "feat(W0): scaffold, toolchain and authenticated edge for INIT-PROJCAT-001"
    open_draft_pr:
      action: open_draft_pr
      title: "[INIT-PROJCAT-001 W0] Scaffold, toolchain and authenticated edge"
      body_path: docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md
      head_ref: feature/INIT-PROJCAT-001-w0-scaffold-edge
      base_ref: develop
```
