# As-built: INIT-PROJCAT-001

Spec: [`../product/INIT-PROJCAT-001.md`](../product/INIT-PROJCAT-001.md). Plan:
[`../reports/Implementation-Plan-INIT-PROJCAT-001.md`](../reports/Implementation-Plan-INIT-PROJCAT-001.md).

## W0 — Scaffold, toolchain and authenticated edge

Status: **merged** — human-accepted (`wave-accepted` label on PR #12 tip `89e574d`, 2026-12-29),
then merged to `develop` by PR #12 (2026-12-29, merge commit `a5bdf6a`). Grounded in
`Ground-Report-INIT-PROJCAT-001-W0.md`. The live `verify_access` output is not stored in the repo;
the label is the recorded acceptance.

### Live

| Capability | REQ / CAP | Behaviour | Verification |
|------------|-----------|-----------|--------------|
| Toolchain | REQ-08 (scaffold) | Python 3.12, Poetry, black, ruff, pyright strict, import-linter layers, pre-commit, `make setup/check/test` | `make check`, `make test`; CI job `ci` |
| App skeleton | REQ-08 | `create_app()` composition root, DI (`injector`), loguru logging, standard error envelope, `GET /health` | `tests/unit/test_app_startup.py` |
| Authenticated edge | REQ-08, CAP-02 | Every route except `/health` requires a valid RS256 bearer token with `exp` and `user_id`; otherwise `401` envelope `UNAUTHORIZED` with no data. Unknown paths are also `401`. API docs/OpenAPI routes are not mounted | `tests/unit/auth/test_auth_middleware.py`; live: `tests/verify/verify_access.py` (human-run; accepted via `wave-accepted`) |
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

### Deferred (as of W0; W1 outcomes are in the W1 section)

| Item | Wave | Outcome |
|------|------|---------|
| SSO token format (D-1) and real token acquisition | W1 | Deferred by POC decision; stand-in adopted (see the D-1 record) |
| Directory/entitlement checks, tier projection, audit tables | W1 | Delivered in W1 |
| All project write, team, ownership, search and freshness behaviour | W2–W7 | Not started |
| Live-coverage self-declaration line for `tests/verify/verify_access.py` (GF-01) | W1 | Delivered in W1 (first lines of the script) |
| Exited-employee denial and directory fail-closed (REQ-08); audit entries and admin-only read (REQ-37) | W1 | Delivered in W1 |

## W1 — Identity, entitlement, tier projection and audit foundation

Status: **human-accepted** (`wave-accepted` label on PR #13 tip `30810b4`, 2026-12-30); not yet
merged. Grounded in `Ground-Report-INIT-PROJCAT-001-W1.md`. `make check` and `make test` are
green. The live `verify_access` output is not stored in the repo; the label is the recorded
acceptance. The migration revision is generated; **applying it is human-owned**.

### Live (code present, unit-verified)

| Capability | REQ / CAP | Behaviour | Verification |
|------------|-----------|-----------|--------------|
| Directory stand-in | REQ-07, 08, 33 | `DirectoryClientService` reads `APP_DIRECTORY_USERS_PATH` on **every** lookup (so an edit applies next request); memo lives only inside one request scope; unreachable/malformed source → `DirectoryUnavailableError` (503, ERROR log, no payload). Fails at startup if the file is unreadable | `tests/unit/infra/test_directory_client_service.py`, `test_directory_contract.py` |
| Entitlement | REQ-06, 07, 08, 33 | `EntitlementService.tier_for`: leadership → Commercial; owner/custodian → Commercial (admin owner without leadership → Team until approved); admin → Team; active member (active project) or final-team member (closed project) → Team; else Basic. Exited/unknown caller never reaches a tier | `tests/unit/business_services/test_entitlement_matrix.py` |
| Tier projection | REQ-06, 23 | `TierProjectionService` is the only builder of `BasicProject` ⊂ `TeamProject` ⊂ `CommercialProject`; higher-tier fields are absent, not null; confidential client shows the descriptor | `test_tier_projection.py`, `tests/unit/api/test_route_projection_coverage.py` |
| Record read / list | REQ-06, 07, 08, 38 | `GET /api/v1/projects/{project_id}` (with `ETag` = project version) and `GET /api/v1/projects?limit&offset`; list rows are projected at their own tier | `tests/unit/api/test_project_read_routes.py` |
| Denial log | REQ-38 | Own transaction after the decision; a failed write logs ERROR and does not change the response. Written for exited/unknown caller, above-tier record read, non-admin audit read | `test_audit_denial_repositories.py`, `test_project_read_routes.py` |
| Audit log + admin read | REQ-37 | Append-only table (trigger rejects UPDATE/DELETE/TRUNCATE); `AuditRepository.append(session, …)` shares the business transaction and raises `AuditWriteError` on failure; `GET /api/v1/audit-entries` is admin-only (filters: project, event type, actor, time range; paging); no write method exists | `test_audit_routes.py`, `test_audit_denial_repositories.py` |
| Core schema | REQ-06, 36 | `projects` (with `version`, confidential flag, back-filled marker, handover-completion timestamp), `project_memberships`, `audit_log`, `denial_log` | `test_project_repository.py`; revision `postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py` |
| Layer guards | REQ-06 | Import-linter: routes never import `src.database`; business services never import ORM schema; only the entitlement service imports the directory client | `make layers` |

Postgres-only cases (repository round trip, audit append-only rejection of UPDATE/DELETE/TRUNCATE,
filters) run only when `PROJCAT_TEST_DATABASE_URL` is set; otherwise they skip in `make test`.

### Live verify (human-run, not claimed here)

`tests/verify/verify_access.py` (covers CAP-02; extends the W0 file) with `seed_projects.json` and
`tests/_helpers/seed.py`: Basic-only record and list, member Team/Basic and next-request membership
change, exited identity on record/list/audit, admin audit read. Look-at: audit table rows for the
seeded audited change (actor, time, event type, project). The seeded audit row is append-only and
stays after teardown (`SMOKE-` subject).

### Deviations and notes

- **D-1 stand-in.** See the D-1 record above. Nothing here is verified against the real SSO/directory.
- **Full-detail and tier models share `src/models/project_models.py`** (as the plan's file list
  says), so import-linter cannot forbid `src.api` from importing only the full-detail model. That
  rule is enforced on the syntax tree in `test_route_projection_coverage.py`; the layer contracts
  cover the persistence and directory boundaries.
- **Route enumeration:** FastAPI wraps included routers, so the coverage test flattens them and
  cross-checks the OpenAPI paths; it also asserts the classified routes are really found.
- **Real client name is Team tier** (PM-1 default). Basic carries `client` (descriptor if confidential).
- **Basic tier omits** the stale and overdue flags (W7), Team omits links, planned-end history and
  handover content (W3/W4); all additive later.
- **Denial for a record read** is written whenever the caller's tier is below Commercial (a record
  read asks for the whole record). List reads write no denial entries. Denial logging of an
  unauthenticated request at the edge is **not** implemented (the W0 middleware has no database
  hook; out of W1 file scope).
- **Leadership and Commercial approval:** leadership comes from the stand-in row; the approval
  store arrives in W5, so no project is "approved" in W1.
- **Domain, industry and tech stack** are plain columns until the W2 value lists exist.
- **Audit emitters:** the vocabulary and write/read paths exist; the events themselves are emitted
  by W3+ writes. The live seed writes one audit row directly through the repository.
- **Append-only** is enforced by trigger for every role including the table owner; privilege
  REVOKEs are a deploy-time step (role names are not known here).
- **Migration:** one revision covers all four tables (the create script refuses a second revision
  while the database is not at head, and applying is human-only). The trigger SQL was added to the
  generated revision after review (autogenerate does not emit triggers).
- **Directory failure** is a 503 envelope `DIRECTORY_UNAVAILABLE` with no project data.

### Deferred

| Item | Wave |
|------|------|
| Real SSO/directory verification (D-1) and real token acquisition | after POC |
| S-1: name audit read and employee lookup in the CTR-01 entry point (DEP-03). **Waived** by the spec owner/PM (comment on PR #13, 2026-12-30); the CTR-01 text amendment is deferred to the spec lane (GF-01) | spec revision |
| Employee lookup operation (TDD 3.6) | W3+ (first needed by successor/member/custodian naming) |
| Writes: records, membership, handover, ownership; value lists; search; freshness; coverage | W2–W7 |

## W1 — D-1 record (premise: organisation SSO/directory)

**D-1 status: deferred by POC decision; stand-in adopted.** Flagged for **PE sign-off** (TASK-W1-01
exit proof is PE review of this section before TASK-W1-02 is relied on). The real SSO/directory was
**not** contacted and **nothing below is verified against it**. ADR-003 stays conditional on D-1.

| D-1 question (plan TASK-W1-01) | Outcome | Evidence |
|---|---|---|
| Token format (static-key JWT or not) | **Not verified against the real SSO.** Stand-in: tokens are RS256 JWTs signed locally with a POC key; the API verifies them with the configured public key (the W0 edge, unchanged). `user_id` claim name is a stand-in choice, not confirmed against a real token | `tests/_helpers/tokens.py::build_signed_token`; `tests/unit/auth/test_auth_middleware.py` |
| Per-request employment / admin-group lookup | **Not verified against the real directory.** Stand-in: `DirectoryClientService` reads a config file (`APP_DIRECTORY_USERS_PATH`) on **every** lookup, so an edit takes effect on the next request | `tests/unit/infra/test_directory_client_service.py` |
| Batch lookup available | **Unknown for the real directory.** The service exposes `resolve_many`; the stand-in answers it from the same file | `tests/unit/infra/test_directory_contract.py` |
| Exited test identity | Stand-in identity `emp-exited` (row with `employed: false`). No real exited identity exists | `tests/fixtures/cap-02-access/directory_users.example.json` |
| Fallback adopted | Config-backed stand-in behind `DirectoryClientService` (users carry `employed` and `is_admin`). Replacing it with the real client later changes only that service; the contract tests in `test_directory_contract.py` are the swap check | this section |

Leadership is also read from the stand-in row (`is_leadership`, default `false`) because the in-app
leadership grant store (REQ-32) is W5; the entitlement service treats it as a caller fact.

## Testing harness

Profile `python-backend`. Details: [`tests/README.md`](../../../tests/README.md).

| Layer | Command | In CI |
|-------|---------|-------|
| Static check | `make check` | yes |
| Unit | `make test` | yes |
| Live verify | `.venv/bin/python -m tests.verify.verify_access` | no (needs running stack) |
