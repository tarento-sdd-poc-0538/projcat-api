# Wave execution — INIT-PROJCAT-001 W1

| Field | Value |
|-------|-------|
| Initiative | INIT-PROJCAT-001 |
| Spec path | `docs/specification/product/INIT-PROJCAT-001.md` |
| Smoke command (human) | `.venv/bin/python -m tests.verify.verify_access` |
| Wave | W1 — Identity, entitlement, tier projection and audit foundation |
| Wave issue | https://github.com/tarento-sdd-poc-0538/projcat-api/issues/5 (EPIC #3) |
| Wave head context | Bound by Forge/human: `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` (local only; not on `origin`) |
| WorkManifest source | plan §9 (immutable intent — not mutated) |
| Outcome | pass |

Final runs on the wave tree: `make check` exit 0 (black/ruff clean, pyright strict `0 errors, 0 warnings`,
import-linter `Contracts: 4 kept, 0 broken`); `make test` exit 0 (**121 passed, 6 skipped** — the six
skips are the Postgres-only cases). With `PROJCAT_TEST_DATABASE_URL` pointing at a scratch Postgres the
same suite ran **127 passed, 0 skipped** (scratch database dropped afterwards; this is unit/integration
evidence, not live-verify evidence). `.venv/bin/python prayog-skills/scripts/workmanifest_contract.py
docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md --base-path .` → "WorkManifest
contract passed." (it reported five `live_coverage_mismatch` errors before the as-built rewording, O-3).

## Completed TASKS

| TASK | Implements | Declared files | Proof expected (manifest) | Observed (command / evidence) | Status |
|------|------------|----------------|---------------------------|-------------------------------|--------|
| TASK-W1-01 | REQ-08, REQ-33 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md`, `tests/config.yaml.example`, `tests/_helpers/tokens.py` | review: PE reviews the D-1 section before TASK-W1-02 starts | D-1 record written: **"deferred by POC decision; stand-in adopted"**, flagged for PE sign-off; no claim about the real SSO/directory (all four D-1 questions answered as "not verified against the real service" with the stand-in evidence). `tokens.py` gained `build_signed_token` (RS256, POC key); `config.yaml.example` gained `auth`/`seed`. `make check` + `make test` exit 0. **PE review not obtained before TASK-W1-02 started** (operator-authorised stand-in; see Decisions) | green (PE review pending) |
| TASK-W1-02 | REQ-07, REQ-08, REQ-33 | `src/infra_services/directory_client_service.py`, `src/models/directory_models.py`, `src/exceptions/directory_exceptions.py`, `tests/unit/infra/test_directory_client_service.py`, `tests/unit/infra/test_directory_contract.py` | `.venv/bin/pytest tests/unit/infra -q` exit 0 | `25 passed` in `tests/unit/infra` (9 service cases: memo within one request scope, new request re-calls, unknown user memoised, unreachable → `DirectoryUnavailableError` + ERROR log without payload, malformed file, missing file fails at startup, file re-read on every call, lookup before initialize fails fast; contract suite 5 cases × 2 sources). **Real-directory run: not performed** (D-1 deferred) — the contract suite ran against the recorded fake and the config-file stand-in only | green (real-directory evidence N/A by POC decision) |
| TASK-W1-03 | REQ-06, REQ-36 | `src/database/postgres/schema/{project,membership}_schema.py`, `src/database/postgres/repository/{project,membership}_repository.py`, `src/models/project_models.py`, `postgres_migrations/env.py`, `tests/unit/database/test_project_repository.py` | `.venv/bin/pytest tests/unit/database/test_project_repository.py -q` exit 0; revision via the script | `5 passed, 1 skipped` (the skip is the Postgres round-trip; it passed against a scratch Postgres: `6 passed`). Repositories return `ProjectDetail`/`MemberDetail`, asserted not ORM. Revision created by `./scripts/create_postgres_migration.sh "w1 projects memberships audit and denial logs"`: **`postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py`** (one revision for TASK-W1-03 and -04; see Decisions). Not applied (human-only) | green |
| TASK-W1-04 | REQ-37, REQ-38 | `audit_schema.py`, `audit_repository.py`, `denial_repository.py`, `src/models/audit_models.py`, `src/exceptions/audit_exceptions.py`, `tests/unit/database/test_audit_denial_repositories.py` | `.venv/bin/pytest tests/unit/database/test_audit_denial_repositories.py -q` exit 0 | `3 passed, 5 skipped` in `make test`; with scratch Postgres `8 passed`: append failure → `AuditWriteError` and the fake transaction scope logs `rollback`; failed denial write logs ERROR and returns False without raising; Postgres: `UPDATE`, `DELETE` and `TRUNCATE` on `audit_log` are rejected ("append-only"), append/read filters work. Append-only is a trigger (all roles incl. owner); the same trigger SQL was added to the generated revision after review | green |
| TASK-W1-05 | REQ-06, REQ-07, REQ-08, REQ-33 | `src/business_services/entitlement_service.py`, `src/models/entitlement_models.py`, `tests/unit/business_services/test_entitlement_matrix.py` | `.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q` exit 0 | `17 passed`: one case per access-matrix row (employee, active member, rolled-off, final team, non-final on closed, two-project member, admin, owner, custodian, admin owner/custodian before and after approval, leadership, admin+leadership), membership change on next call, exited caller never reaches a tier, unknown/exited resolve as not employed, directory failure propagates | green |
| TASK-W1-06 | REQ-06, REQ-23, REQ-33 | `src/business_services/tier_projection_service.py`, `src/models/project_models.py` (modify), `.importlinter`, `tests/unit/business_services/test_tier_projection.py`, `tests/unit/api/test_route_projection_coverage.py` | the two pytest files `&& make check` exit 0 | `19 passed` and `make check` exit 0. Exact field sets per type, higher-tier fields absent (not null), confidential descriptor, real name only at Team, list rows at their own tier. Route guard: every `/api/v1` route must be classified; an unclassified (even `include_in_schema=False`) route is detected; an admin-grant route would be detected; only the projection service constructs tier models; `src.api` never imports `ProjectDetail`/`MemberDetail`. `make layers` observed **BROKEN** when a temporary `src/api` module imported a repository (module removed; contracts back to `4 kept, 0 broken`). The symbol-level full-detail rule is on the syntax tree, not import-linter (see Decisions) | green |
| TASK-W1-07 | REQ-06, REQ-07, REQ-08, REQ-38 | `src/api/v1/project_read_routes.py`, `src/business_services/project_read_service.py`, `src/api/v1/__init__.py`, `tests/unit/api/test_project_read_routes.py` | `.venv/bin/pytest tests/unit/api/test_project_read_routes.py -q` exit 0 | `17 passed`: Basic-only reader gets exactly the Basic field set and one denial entry (caller, project, requested tier, reason); member/admin get Team, owner/leadership get Commercial; exited → 401 envelope, no repository call, denial entry; unknown caller denied; directory failure → 503 `DIRECTORY_UNAVAILABLE`, no data, ERROR logged; exited state and membership change apply on the next request; list rows at their own tier with no denial entries; 404; paging validation; failed denial write leaves the response unchanged; `ETag` = project version | green |
| TASK-W1-08 | REQ-37 | `src/api/v1/audit_routes.py`, `src/business_services/audit_read_service.py`, `tests/unit/api/test_audit_routes.py` | `.venv/bin/pytest tests/unit/api/test_audit_routes.py -q` exit 0 | `12 passed`: admin reads newest-first with actor/time/event type/project; filters (project, event type, actor, time range) and paging; non-admin (incl. leadership-only) → 403 and a denial entry; exited → 401 and denial entry; bad filter 422; the audit path exposes only GET. **Carries DEP-03 / S-1 (O-1): not resolved here** | green |
| TASK-W1-09 | REQ-06, REQ-07, REQ-08, REQ-37 | `tests/verify/verify_access.py` (modify), `tests/fixtures/cap-02-access/seed_projects.json`, `tests/_helpers/seed.py` | `.venv/bin/python -m tests.verify.verify_access` (human-run at `wave-acceptance`) | **Not run, by design.** Script, seed pack and seed helper delivered; the coverage line is the first line of the script. Scenario logic proven in-process: `tests/unit/test_verify_access_probes.py` → `5 passed` (13 scenario `PASS:` lines against the real app with in-memory repositories; a deliberately leaking projection makes the scenarios exit 1). Live evidence = `wave-accepted` on the tip | green (unit/check only) |
| TASK-W1-10 | REQ-06 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md`, `docs/specification/as-built/implementation-status.md` | review: PE reviews docs against W1 code | W1 section, D-1 record and deviations written; index row overwritten in place (W0–W1); W0 "awaiting signoff" wording corrected to merged (O-5); literal coverage text removed from the Deferred table (O-3). `README.md` and `tests/README.md` updated for the new env var, stand-in tokens, identity classes and feature map. **PE review pending** | green (PE review pending) |

## Files touched beyond the declared `files[]` (the declared files need them)

| Path | Why |
|------|-----|
| `src/configs/app_settings.py`, `tests/conftest.py` | New required `APP_DIRECTORY_USERS_PATH` setting; the shared test environment must provide it and the directory users file |
| `src/di/dependency_container.py`, `src/di/modules/{infra,business_services}_module.py` | Register the new infra and business services (pre-implement contract note) |
| `src/app.py` | Mount `api_router` (pre-implement note: TASK-W1-07 must register the routers) |
| `src/exceptions/base_exceptions.py` | `ForbiddenError` (403) and `NotFoundError` (404) |
| `src/api/v1/dependencies.py`, `src/api/v1/audit_routes.py` | Shared v1 dependencies per `architecture.mdc`; the audit route module is TASK-W1-08's own file |
| `src/models/project_models.py` (TASK-W1-04/-07 additions) | `TierType` (used by the denial entry before the tier models exist), `ProjectReadResult`, `ProjectPage` |
| `src/models/audit_models.py` (TASK-W1-08 addition) | `AuditPage` |
| `tests/_helpers/config.py`, `tests/_helpers/api_paths.py` | Config models for `auth`/`seed`/seed pack; audit path |
| `tests/fixtures/cap-02-access/directory_users.example.json`, `identities.example.json` | Stand-in directory users; identity class names for the verify script |
| `tests/unit/test_verify_access_probes.py` | In-process proof of the new verify scenarios |
| `tests/unit/{api,business_services,database}/__init__.py` | Package markers |
| `README.md`, `tests/README.md` | Required env var; the pre-implement "must update" list (feature map, identity classes) |

## Decisions and deviations

- **D-1 (operator decision):** real SSO/directory deferred by POC decision; config-backed stand-in behind
  `DirectoryClientService` (users with `employed`, `is_admin`; exited identity = a row with `employed:
  false`); tokens stay locally signed RS256. The real directory was not contacted and nothing is claimed
  verified. **Flagged for PE sign-off.** TASK-W1-01's exit proof (PE review before TASK-W1-02 starts) was
  not satisfied before TASK-W1-02 began.
- **Leadership/approval:** the in-app leadership grant and Commercial-approval stores are W5. Leadership
  is read from the stand-in row; no project is "approved" in W1.
- **One migration revision** for the four W1 tables. The create script refuses a second revision while the
  database is not at head, and applying is human-only, so TASK-W1-03 and -04 share it. The append-only
  trigger SQL was added to the generated revision after review (autogenerate emits no triggers).
- **Full-detail vs tier models share `project_models.py`** (plan file list). Import-linter works on
  modules, so "`src.api` may not import a full-detail model" is checked on the syntax tree in the
  route-coverage test; import-linter enforces the persistence, ORM-schema and directory boundaries.
- **Denial semantics:** a record read asks for the whole record (requested tier Commercial); a denial is
  written whenever the caller's tier is lower. List reads write no denial rows. Denial logging of an
  unauthenticated request *at the edge* is not implemented (the W0 middleware has no database hook).
- **Tier field sets** are exactly as in `test_tier_projection.py`: real client name at Team (PM-1);
  stale/overdue flags (W7), links, planned-end history and handover content (W3/W4) are additive later.
- **Directory failure** answers 503 `DIRECTORY_UNAVAILABLE` with no project data (fail closed, Q-02).
- **Route enumeration:** FastAPI wraps included routers (`_IncludedRouter`), so `app.routes` alone is empty
  for them. A first version of the route guard passed vacuously; the final version flattens them,
  cross-checks the OpenAPI paths, and asserts the classified routes are found.
- Scratch Postgres: a throw-away database on the developer's local server was used for the migration
  autogenerate and the Postgres-only cases, then dropped. No revision was applied anywhere.

## Live verify (human — not claimed here)

- Planned script: `.venv/bin/python -m tests.verify.verify_access` under `tests/verify`
- Prove rungs: `CAP-02` (REQ-06, REQ-07, REQ-08, REQ-37). No `J-*` rung in W1
- Fixtures: `tests/fixtures/cap-02-access/seed_projects.json`, `tests/fixtures/cap-02-access/identities.example.json`
  (also `directory_users.example.json` for the API under test)
- Prerequisites: Postgres migrated to head by a human (`./scripts/run_postgres_migration.sh head`); API
  running against it with `APP_DIRECTORY_USERS_PATH` and the public key matching the POC signing key;
  `tests/config.yaml` with `auth`, `seed`, `fixtures.seed_pack_path` (see `tests/README.md`)
- Look-ats: `Audit table → rows for the seeded audited change` → entries carry actor, time, event type, project
  (the seeded audit row is append-only and stays after teardown; subject `SMOKE-contract_value_band`)
- Stop condition: any Team or Commercial content in a Basic-only response → reject, do not start W2
- Agent created planned FILE + fixtures: **yes** — **did not** run smoke/sandbox or claim look-at success.
  Ack = label `wave-accepted` on the Draft PR tip (human only)

## Open items for humans

- PE sign-off on the D-1 stand-in record (TASK-W1-01) and PE review of TASK-W1-10 docs.
- S-1 / DEP-03 (O-1): spec-owner/PM to confirm naming audit read and employee lookup in CTR-01 before `wave-signoff`.
- Apply the migration revision before `wave-acceptance`.
- GF-04 (PE review of TASK-W0-05/07) remains a human item from W0.

## Forge readiness

- After this hop: `commit_workspace` (code on bound `head_ref`; the remote head does not exist yet — Forge creates/publishes it). **Not run by this skill.**
- Next external-action: `open_draft_pr` / `wave-pr-action`
  - title: `[INIT-PROJCAT-001 W1] Identity, entitlement, tier projection and audit foundation`
  - body_path: `docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md` (carries Initiative, Spec path, Smoke command per `.github/pull_request_template.md`)
  - head_ref: `feature/INIT-PROJCAT-001-w1-identity-tiering-audit`
  - base_ref: `develop`

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: loop-spec
  outcome: pass
  artifact:
    path: docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W1
    wave_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/5
    current_task: null
    completed_tasks:
      - TASK-W1-01
      - TASK-W1-02
      - TASK-W1-03
      - TASK-W1-04
      - TASK-W1-05
      - TASK-W1-06
      - TASK-W1-07
      - TASK-W1-08
      - TASK-W1-09
      - TASK-W1-10
    implements: [REQ-06, REQ-07, REQ-08, REQ-23, REQ-33, REQ-36, REQ-37, REQ-38]
    commands:
      check_command: make check
      test_command: make test
    human_prove:
      verify_command: .venv/bin/python -m tests.verify.verify_access
      covers: [CAP-02, REQ-06, REQ-07, REQ-08, REQ-37]
      fixtures:
        - tests/fixtures/cap-02-access/seed_projects.json
        - tests/fixtures/cap-02-access/identities.example.json
      human_observations:
        - "Audit table rows for the seeded audited change carry actor, time, event type, project"
    d1:
      status: deferred-by-poc-decision
      stand_in: config-backed DirectoryClientService; locally signed RS256 tokens
      pe_signoff_pending: true
    pe_review_pending: [TASK-W1-01, TASK-W1-10]
    human_before_acceptance:
      - apply migration postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py
      - confirm S-1 / DEP-03 (CTR-01 audit read and employee lookup)
    observations_handled: [O-1, O-2, O-3, O-4, O-5, O-6, O-7, O-8, O-9]
    workmanifest_contract: pass (with --base-path .)
  next_candidates:
    - wave-pr-action
  human_checkpoint: false
  external_action: true
  forge:
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w1-identity-tiering-audit
      message: "feat(W1): identity, entitlement, tier projection and audit foundation for INIT-PROJCAT-001"
      paths:
        - .importlinter
        - README.md
        - docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
        - docs/specification/as-built/implementation-status.md
        - docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md
        - postgres_migrations/env.py
        - postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py
        - src/api/v1/__init__.py
        - src/api/v1/audit_routes.py
        - src/api/v1/dependencies.py
        - src/api/v1/project_read_routes.py
        - src/app.py
        - src/business_services/audit_read_service.py
        - src/business_services/entitlement_service.py
        - src/business_services/project_read_service.py
        - src/business_services/tier_projection_service.py
        - src/configs/app_settings.py
        - src/database/postgres/repository/__init__.py
        - src/database/postgres/repository/audit_repository.py
        - src/database/postgres/repository/denial_repository.py
        - src/database/postgres/repository/membership_repository.py
        - src/database/postgres/repository/project_repository.py
        - src/database/postgres/schema/audit_schema.py
        - src/database/postgres/schema/membership_schema.py
        - src/database/postgres/schema/project_schema.py
        - src/di/dependency_container.py
        - src/di/modules/business_services_module.py
        - src/di/modules/infra_module.py
        - src/exceptions/audit_exceptions.py
        - src/exceptions/base_exceptions.py
        - src/exceptions/directory_exceptions.py
        - src/infra_services/directory_client_service.py
        - src/models/audit_models.py
        - src/models/directory_models.py
        - src/models/entitlement_models.py
        - src/models/project_models.py
        - tests/README.md
        - tests/_helpers/api_paths.py
        - tests/_helpers/config.py
        - tests/_helpers/seed.py
        - tests/_helpers/tokens.py
        - tests/config.yaml.example
        - tests/conftest.py
        - tests/fixtures/cap-02-access/directory_users.example.json
        - tests/fixtures/cap-02-access/identities.example.json
        - tests/fixtures/cap-02-access/seed_projects.json
        - tests/unit/api/__init__.py
        - tests/unit/api/test_audit_routes.py
        - tests/unit/api/test_project_read_routes.py
        - tests/unit/api/test_route_projection_coverage.py
        - tests/unit/business_services/__init__.py
        - tests/unit/business_services/test_entitlement_matrix.py
        - tests/unit/business_services/test_tier_projection.py
        - tests/unit/database/__init__.py
        - tests/unit/database/test_audit_denial_repositories.py
        - tests/unit/database/test_project_repository.py
        - tests/unit/infra/test_directory_client_service.py
        - tests/unit/infra/test_directory_contract.py
        - tests/unit/test_verify_access_probes.py
        - tests/verify/verify_access.py
    open_draft_pr:
      action: open_draft_pr
      title: "[INIT-PROJCAT-001 W1] Identity, entitlement, tier projection and audit foundation"
      body_path: docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md
      head_ref: feature/INIT-PROJCAT-001-w1-identity-tiering-audit
      base_ref: develop
```
