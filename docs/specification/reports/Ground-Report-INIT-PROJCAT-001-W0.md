# Ground report — INIT-PROJCAT-001 W0

| Field | Value |
|-------|-------|
| Wave | W0 — Scaffold, toolchain and authenticated edge |
| Spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Initiative | INIT-PROJCAT-001 |
| Date | 2026-12-29 |
| Wave head (exact) | `feature/INIT-PROJCAT-001-w0-scaffold-edge` @ `89e574dc9c86095ac913b460f597eff2f86901f0` — reviewed head for sign-off |
| PR URL (if any) | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/12 (Draft, base `develop`) — read-only context |
| Status | Draft |
| Review deadline | 2026-12-31 |
| Deciders | Tech lead / reviewer: PE — explicit LGTM required |
| Outcome | pass |
| Outcome reason | Both assigned REQs have verified artifacts for their W0 scope, G1–G10 hold, no Blocking `GF-*` is open, and the exact-head package is ready. Three `GF-*` remain open as Should fix / Verify. |
| Assigned REQs | REQ-08, REQ-37 (plan §9 TASK `implements` for W0; CAP-02 live rung) |

## Evidence sources (separate layers)

| Layer | Source | Summary |
|-------|--------|---------|
| Unit | `make test`, re-run for this report | 27 passed in 0.33s. It matches the `Wave-Execution-INIT-PROJCAT-001-W0.md` count. |
| Static | `make check`, re-run for this report | Exit 0. Ruff passed, pyright reported 0 errors, 0 warnings, and import-linter reported `Layered architecture - no cross-layer imports KEPT` (1 kept, 0 broken). |
| Ground | `{ground_command}` is not defined (Pre-Implement: N/A). Manual scan of `src/` and `tests/**` | Entry points and behaviours below were read in source and matched to the unit tests. |
| Accept | Label `wave-accepted` on PR #12 tip `89e574d`, applied by `devendra-tarento` at 2026-12-29T10:31:47Z | Human wave-acceptance for CAP-02 / `tests.verify.verify_access`. The script's output is not in the repo, so the label is the only record of the live run. |

## Automated ground check output

`{ground_command}` is not defined in the harness profile, so there is no automated output. Manual REQ validation (G2) is in the checklist below.

## REQ checklist (wave-assigned only)

| REQ | Spec claim | Verified artifact | CAP/J covers | Look-ats | Status |
|-----|-----------|-------------------|--------------|----------|--------|
| REQ-08 (W0 scope) | Only current employees use the catalogue. Unauthenticated callers get no project data. | Entry point `AuthMiddleware` (`src/common/auth/auth_middleware.py`), mounted in `create_app()` (`src/app.py`). Without a valid RS256 token with `exp` and `user_id`, every path except `/health` returns `401` envelope `UNAUTHORIZED`. Unit proof: `tests/unit/auth/test_auth_middleware.py` (14 cases: no token, bad signature, expired, no `exp`, no `user_id`, alg confusion, `alg=none`, malformed header, unknown route). Live: `tests/verify/verify_access.py` plus fixture `tests/fixtures/cap-02-access/identities.example.json`. | CAP-02 | N/A (scriptable) | pass for W0 scope. The exited-employee and directory-unreachable cases are partial by plan (see GF-02). |
| REQ-37 (W0 scope) | Audited events are recorded durably in the same transaction as the business write. | Foundation only: `PostgresService.get_session_factory()` (`src/infra_services/postgres_service.py`) yields one session that commits on clean exit and rolls back on error. Unit proof: `tests/unit/infra/test_postgres_service.py` (6 cases). Migration scripts: `scripts/create_postgres_migration.sh` (human-run apply). | N/A (CAP-02 lists REQ-37, but W0 has no audited operation) | N/A | pass for W0 scope. The audit table, entries and admin-only read are not in W0 (see GF-03). |

## Boundary checks

| Rule | Source | Status |
|------|--------|--------|
| Audit and business writes share one session / transaction | ADR-004 | pass — session factory is built for this; the audit table is not in W0 |
| No directory state read in W0 | ADR-003 | pass — the middleware verifies the token only |
| Single-tenant: only `user_id` consumed; `tenant_id` and `role` are never read | TDD §3.7 (FF-06) | pass — asserted by unit tests, and the source never references them |
| Thin `main.py`, single `create_app()` composition root | `architecture.mdc` | pass |
| DI via `injector`, `@inject` on `__init__`, `reset_container()` for tests | `dependency-injection.mdc` | pass — the file is `src/di/dependency_container.py` (plan said `container.py`, see L-02) |
| Explicit infra lifecycle (`initialize` / `close` / `health_check`) | `infra-services.mdc` | pass — `PostgresService` |
| Layered imports | `python-tooling.mdc` (`.importlinter`) | pass — contract KEPT |
| Fail fast on bad key config | `fail-fast.mdc` | pass — `AuthConfig.from_key_path` raises at startup; covered by tests |
| Migrations: create script only, agent never applies | `database-migrations.mdc` | pass — `run_postgres_migration.sh` exists and was not run |

## Cross-spec contracts consumed

W0 is the first wave and consumes no prior-wave contracts. The "unconfirmed" items carried from `/pre-implement` are listed below.

| Assumed contract | Source | Match? |
|-----------------|--------|--------|
| none (first wave) | — | N/A |
| Platform `AuthMiddleware` chassis | `Pre-Implement-INIT-PROJCAT-001-W0.md` | not confirmable — implemented from `architecture.mdc` text (L-03) |
| D-1: SSO issues RS256 JWTs verifiable with a static key | TDD §9 | unverified — first task of W1 |

## Discrepancies (must fix before human checkpoint)

| ID | REQ | Finding | Severity |
|----|-----|---------|---------|
| GF-01 | REQ-08 | `tests/verify/verify_access.py` has no `prayog:covers:` marker. A repo-wide grep for `prayog:covers` finds nothing. Plan §6 requires `prayog:covers: CAP-02, REQ-08` in the first ~20 lines. W1 modifies this file and the overlap check relies on the marker. | Should fix |
| GF-02 | REQ-08 | The spec rows for REQ-08 include exited employees (exit status applies on the next request) and fail-closed when the directory is unreachable. W0 proves token denial only. This is planned for W1 (ADR-003, TASK-W1-01), so the claim is partial by design. | Verify |
| GF-03 | REQ-37 | W0 delivers the session foundation only. Audit entries, immutability and the admin-only read have no code or test yet, and the as-built Deferred table lists them for W1. | Verify |
| GF-04 | REQ-08 | TASK-W0-05 (`ci.yml`, `tests/README.md`) and TASK-W0-07 (as-built docs) were marked "pending PE review" in the wave report. No review is visible on PR #12. The `ci` and `policy-branch-name` checks are SUCCESS. | Verify |

None is Blocking.

## Learning cited

| L-id | Class | How it affects this ground |
|------|-------|----------------------------|
| L-01 | SPEC | The TASK-W0-01 proof is satisfied only by the later real tests. This report relies on the final `make check` and `make test` runs. |
| L-02 | SPEC | Explains `src/di/dependency_container.py` versus the plan's `container.py`. Contracts below use the real path. |
| L-03 | SPEC | The `user_id` claim name and D-1 are open. This is carried into the W1 contracts and into GF-02. |
| L-04 | HARNESS | Pre-commit pins versus the Poetry venv. This does not change REQ grounding because CI uses `make check`. |

## Contracts produced by this wave

| Contract | Module / component | Entry point | Input shape | Output shape | Invariants | Next wave |
|----------|--------------------|-------------|-------------|--------------|------------|-----------|
| Authenticated edge | `src/common/auth/auth_middleware.py` | `AuthConfig.from_key_path(key_path, public_paths)`, `AuthMiddleware(app, config)`; mounted in `create_app()` | HTTP request with an `Authorization` header holding `Bearer` and an RS256 token with `exp` and a non-empty `user_id` claim | A valid token sets `request.state.auth` to an `AuthContext`. Anything else returns `401` with an error envelope and code `UNAUTHORIZED` | Deny by default. Only `/health` is public. RS256 only. Startup fails on a missing or non-RSA key. | W1 |
| Auth context | `src/models/auth_models.py` | `AuthContext` | verified claims | `user_id` (non-empty string); `tenant_id` and `role` optional and never populated | Nothing reads `tenant_id` or `role` (TDD §3.7) | W1 |
| Error envelope | `src/models/error_models.py`, `src/exceptions/base_exceptions.py` | `BaseAppException` subclass with `code`, `status_code`, `message`; handler registered in `create_app()` | a raised exception | JSON body with an `error` object holding `code` and `message`, and the exception's HTTP status | Every handled error uses this shape. Codes are stable strings. | W1+ |
| Composition root and DI | `src/app.py`, `src/di/dependency_container.py`, `src/di/modules/` | `create_app(extra_modules)`; `configure_container`, `get_container`, `provide_service`, `initialize_all_services`, `close_all_services`, `reset_container`; `_INFRA_SERVICE_TYPES = (PostgresService,)` | optional injector modules (test overrides) | a configured app / container | Services start in tuple order. Tests call `reset_container()`. New infra services are added to the tuple. | W1+ |
| Postgres session | `src/infra_services/postgres_service.py` | `PostgresService.get_session_factory()` returning a `PostgresSessionFactory` | none | an async context manager yielding one session | One session is one transaction: commit on clean exit, rollback on exception. A caller writes business and audit rows in the same session (ADR-004). Calling before `initialize()` raises `RuntimeError`. Connection failure raises `PostgresConnectionError` (code `POSTGRES_CONNECTION_FAILED`, 503). | W1 |
| Migrations | `postgres_migrations/`, `alembic.ini`, `scripts/create_postgres_migration.sh` | create script with a message argument | revision message | a new autogenerate revision file | Revisions come only from the create script. Apply (`run_postgres_migration.sh`) is human-owned. No revision exists yet. | W1 |
| Settings | `src/configs/app_settings.py` | `AppSettings.get_instance()` | environment variables | typed settings including `jwt_public_key_path` and `database_url` | Missing required settings fail at load. | W1+ |
| Test harness | `tests/conftest.py`, `tests/_helpers/`, `tests/verify/verify_access.py` | `make check`, `make test`, `.venv/bin/python -m tests.verify.verify_access`; fixtures `key_pair`, `other_key_pair`, `app_env`; `build_app()` | `tests/config.yaml` copied from the example | exit codes and PASS lines | Unit tests use a fake database via DI override and need no live Postgres. `tests/verify` and `tests/debug` are not collected by `make test`. | W1+ |

## Exact-head merge package (for wave-signoff)

- PR URL / wave head: https://github.com/tarento-sdd-poc-0538/projcat-api/pull/12 @ `89e574dc9c86095ac913b460f597eff2f86901f0` — **expected reviewed head SHA**
- Ground Report path: `docs/specification/reports/Ground-Report-INIT-PROJCAT-001-W0.md`
- Accept evidence: `wave-accepted` on tip (wave-acceptance) — human approved already
- Wave-Execution path: `docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md`
- Learning-Extract path: `docs/specification/reports/Learning-Extract-INIT-PROJCAT-001-W0.md`
- As-built: W0 `human_approved` from wave-acceptance (not re-marked here). The status text in `Implementation-Status-INIT-PROJCAT-001.md` and the index row was updated locally to say the wave is accepted.
- Required merge fields (human fills at `wave-signoff`): `reviewed_head_sha`, `merge_commit_sha`
- Head note: this report, the Learning-Extract file and the as-built edits are uncommitted local changes. If `commit_workspace` pushes them, the PR head SHA moves. Re-confirm the reviewed head SHA at `wave-signoff`.

### Human merge checklist (wave-signoff)

- [ ] Review REQ checklist — REQ-08 and REQ-37 pass for W0 scope; GF-02 and GF-03 are deferrals to W1
- [ ] Review §Contracts produced — accurate and complete for W1
- [ ] Confirm reviewed head SHA matches the package above
- [ ] Confirm human_approved already recorded at wave-acceptance (do not re-mark)
- [ ] Merge the wave PR manually at wave-signoff (human only) — record merge commit SHA
- [ ] Do not ask Gateflow/Forge to merge; no approval-label auto-merge

## Ready for wave-signoff (merge)?

yes — no Blocking `GF-*`. GF-01 (the missing `prayog:covers` marker) should be fixed before or during W1, since W1 modifies `verify_access.py`. GF-04 (PE review of TASK-W0-05 and TASK-W0-07) should be confirmed by the human at sign-off.

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: ground-spec
  outcome: pass
  artifact:
    path: docs/specification/reports/Ground-Report-INIT-PROJCAT-001-W0.md
  blockers: []
  signals:
    wave: W0
    contracts_produced: 7
    assigned_reqs: [REQ-08, REQ-37]
    open_findings:
      - {id: GF-01, severity: should-fix}
      - {id: GF-02, severity: verify}
      - {id: GF-03, severity: verify}
      - {id: GF-04, severity: verify}
    learning_cited: [L-01, L-02, L-03, L-04]
  next_candidates:
    - wave-done-action
  human_checkpoint: false
  external_action: true
  forge:
    action: update_board_status
    ticket: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4
    status: done
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w0-scaffold-edge
      message: "docs(W0): learning extract, ground report and as-built for INIT-PROJCAT-001"
```
