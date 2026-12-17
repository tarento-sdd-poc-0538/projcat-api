---
goal: INIT-PROJCAT-001 — implementation plan
initiative: INIT-PROJCAT-001
status: Planned — P13 waived (see §7)
date_created: 2026-12-17
source_spec: docs/specification/product/INIT-PROJCAT-001.md
feasibility_report: docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md
technical_review: docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md
prd_digest: sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789
impact_map: projcat-meta/prd/reports/Impact-Map-INIT-PROJCAT-001.md
impact_map_revision: 3
repo_scope_digest: sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2
approved_meta_pr_head: a614c99907068c4ec2c8df6735ebf67ee99fbbc7
branch: chore/INIT-PROJCAT-001-spec-projcat-api
review_deadline: 2026-12-22
deciders: PE — spec-lgtm + Approve on exact head after full package
---

# Implementation plan — INIT-PROJCAT-001

Plan only. Nothing in this file is implemented; `src/` and `tests/` do not exist yet (greenfield).

## Source freshness and command contract

| Item | Value | Status |
|------|-------|--------|
| Spec | `docs/specification/product/INIT-PROJCAT-001.md` (sha256 `e50916ef…4779`, equals the digest recorded in TDD and all five ADRs) | CURRENT |
| Feasibility report | `docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md` | CURRENT |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` (Status: Accepted, PE approval on head `1d2abe8`) | CURRENT |
| Impact map / revision | `projcat-meta/prd/reports/Impact-Map-INIT-PROJCAT-001.md` / `3` | CURRENT (`map_revision: 3` in the file) |
| PRD digest (H1) | `sha256:dbb5484d…c789` — recomputed from `projcat-meta/prd/INIT-PROJCAT-001.md`: match | CURRENT |
| Repo scope digest (H2) | `sha256:d358ec27…0fa2` — carried from spec; map revision unchanged | CURRENT |
| Approved meta PR head (G1) | `a614c99907068c4ec2c8df6735ebf67ee99fbbc7`; meta `develop` has no later `prd/` commit | CURRENT |
| Spec branch tip at planning | `0bb4f2efd2efa81c673b5c3233d3aa561ba3b130` (working tree clean) | CURRENT |
| `check_command` | `make check` — defined by `python-tooling.mdc`; the Makefile does not exist yet and is created by TASK-W0-01 | RESOLVED (rule-defined; created in W0) |
| `test_command` | `make test` — defined by `python-tooling.mdc`; created by TASK-W0-01 | RESOLVED (rule-defined; created in W0) |
| `verify_command` | per wave, `.venv/bin/python -m tests.verify.<module>` under `tests/verify` (W0 `verify_access`, W2 `verify_value_lists`, W3 `verify_records`, W4 `verify_team`, W5 `verify_ownership`, W6 `verify_search`, W7 `verify_freshness`); canonical form documented in `tests/README.md` by TASK-W0-05 | RESOLVED |
| `ground_command` | N/A — no automated ground check is defined in the profile or `AGENTS.md`; `/ground-spec` falls back to the manual `source_roots` + `tests/**` scan | N/A |

> `check_command` and `test_command` are canonical in the pinned rules but are
> not yet present in the repository (greenfield). That is why W0 opens the plan
> (FF-08). Until TASK-W0-01 lands, W0 is the only wave that cannot be proven by
> `make check`; its first task is proven by running it once it exists.

## 0. Technical design reference

| Item | Value |
|------|-------|
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Technical review status | Accepted |
| PE sign-off | [x] complete — 2026-12-17 (PE approval review `PRR_kwDOWVaPZ88AAAABfI-SLQ` on head `1d2abe8`; accepted in commit `0bb4f2e`) |
| Resolved ADRs | [ADR-001](../adr/adr-001-tier-projection-component.md) tier projection · [ADR-002](../adr/adr-002-tier-safe-search.md) tier-safe search · [ADR-003](../adr/adr-003-directory-integration.md) directory integration · [ADR-004](../adr/adr-004-audit-persistence.md) audit persistence · [ADR-005](../adr/adr-005-conflict-marker.md) conflict marker — all `Status: Accepted` |
| ADR product-boundary re-check | `changes_user_visible_behavior: false` and `spec_amendment_required: false` confirmed in all five. `adr_boundary_lint.py --require-sources` with sources rebuilt from the spec REQ rows and the feasibility `FF-*` text and all 38 approved REQ-* ids as membership set: **PASS on all five**. `--verify-lint-evidence`: FAIL on all five (recorded digest not reproducible) — **waived**, see §7 P13 |
| Outstanding PM questions | PM-1 (tier of real client name; default Team), PM-2 (admin audit view; default API operation only) — non-blocking, defaults applied |
| Outstanding domain questions | none — all resolved |
| Open engineering items carried from TDD | D-1 (verify directory/SSO assumptions — first task of W1), FF-08 (scaffold wave — W0), FF-10 (UTC clock — W7), S-1 (CTR-01 spec edit before spec merge) |

> Do not start W0 implementation until PE sign-off is marked complete above.
> The P13 waiver in §7 must be confirmed by PE on the PR.

---

## 1. Requirements (REQ) — product ids

Product `REQ-*` ids from the spec, unchanged. REQ-36…38 are engineering-minted rows already in the spec; no shadow ids are introduced.

| ID | Summary | Spec path | Waves |
|----|---------|-----------|-------|
| REQ-01 | An admin can create a project record with mandatory Basic fields and an owner. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-02 | A record cannot be saved with a mandatory field missing. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-03 | The owner can edit their project at all tiers, including after closure. | docs/specification/product/INIT-PROJCAT-001.md | W3, W4 |
| REQ-04 | An admin can back-fill a past project with an owner, Basic and Team fields. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-05 | The owner can change the planned end date of an active project; every change is kept. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-06 | Each viewer receives exactly the fields of the highest tier they are entitled to for that project, and of every lower tier, and no field of a higher tier. | docs/specification/product/INIT-PROJCAT-001.md | W1, W7 |
| REQ-07 | Entitlement is evaluated per project on every read. | docs/specification/product/INIT-PROJCAT-001.md | W1 |
| REQ-08 | Only current employees can use the catalogue. | docs/specification/product/INIT-PROJCAT-001.md | W0, W1 |
| REQ-09 | When a project closes, its active members become the final team and keep Team-tier access for as long as they are employed. | docs/specification/product/INIT-PROJCAT-001.md | W4 |
| REQ-10 | The owner can add a member with a role (and optional responsibilities) to an active project. | docs/specification/product/INIT-PROJCAT-001.md | W4 |
| REQ-11 | Rolling a member off an active project records their history and revokes Team access. | docs/specification/product/INIT-PROJCAT-001.md | W4 |
| REQ-12 | A project cannot be closed without a completed closure handover. | docs/specification/product/INIT-PROJCAT-001.md | W4 |
| REQ-13 | An owner cannot leave ownership without naming a successor. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-14 | An admin can assign a custodian and complete a closure or roll-off handover for a person who exited without doing it. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-15 | Users can search by free text and filter by domain, industry, tech stack, status and date range. | docs/specification/product/INIT-PROJCAT-001.md | W6 |
| REQ-16 | Search never matches on, or returns, content above the viewer's tier. | docs/specification/product/INIT-PROJCAT-001.md | W6 |
| REQ-17 | Each active record has a review due date per the review cycle. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-18 | The owner can confirm the record is current. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-19 | Active records past their review due date are flagged stale to every viewer. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-20 | Active projects past their planned end date are flagged overdue for closure. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-21 | Admins can see the two kill-criterion measures for a chosen period. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-22 | An admin can mark a project confidential with a generic client descriptor. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-23 | Viewers at Basic tier see only the descriptor of a confidential project, never the client name. | docs/specification/product/INIT-PROJCAT-001.md | W1, W3, W6 |
| REQ-24 | An admin can edit Basic and Team fields of any project, active or past. | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-25 | Domain, industry and tech stack take values only from the admin-maintained lists. | docs/specification/product/INIT-PROJCAT-001.md | W2, W3 |
| REQ-26 | An admin can add, rename, retire and merge list values. | docs/specification/product/INIT-PROJCAT-001.md | W2 |
| REQ-27 | Retiring or merging a value in use moves its projects to a replacement value. | docs/specification/product/INIT-PROJCAT-001.md | W2 |
| REQ-28 | An owner can request a missing value; an admin approves or rejects it. | docs/specification/product/INIT-PROJCAT-001.md | W2 |
| REQ-29 | An owner or custodian who is an admin without leadership has Team-tier rights only on that project until leadership approves Commercial access. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-30 | An owner or an admin can reassign ownership at any time to a current employee. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-31 | The owner or an admin can add, edit and remove labelled links (wiki, repository, CRM). | docs/specification/product/INIT-PROJCAT-001.md | W3 |
| REQ-32 | An admin can grant and revoke the leadership role. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-33 | Admin rights follow membership of the admin SSO group; there is no in-app grant or removal. | docs/specification/product/INIT-PROJCAT-001.md | W1, W5 |
| REQ-34 | Records whose owner exited, and active members who exited without roll-off, are surfaced in the coverage view. | docs/specification/product/INIT-PROJCAT-001.md | W7 |
| REQ-35 | Leadership can list pending Commercial-access requests and approve or deny them. | docs/specification/product/INIT-PROJCAT-001.md | W5 |
| REQ-36 | A concurrent edit never silently overwrites another edit. | docs/specification/product/INIT-PROJCAT-001.md | W1, W3, W7 |
| REQ-37 | Every audited event is recorded durably with who, when and what. | docs/specification/product/INIT-PROJCAT-001.md | W0, W1, W2, W3, W4, W5 |
| REQ-38 | Denied attempts to reach Team or Commercial content are logged for review. | docs/specification/product/INIT-PROJCAT-001.md | W1 |

---

## 2. Implementation phases

Wave order is strictly linear (W0 → W7); each wave ships one Draft PR and one wave-acceptance. Wave branches follow `feature/INIT-PROJCAT-001-w{N}-{slug}`.
Scaffold tasks in W0 cite the first REQ they enable (FF-08) because every TASK must implement at least one product REQ; the toolchain command in the proof is the real exit evidence.

### Phase W0 — Scaffold, toolchain and authenticated edge

**GOAL-W0:** A runnable, CI-gated FastAPI skeleton (toolchain, layering contracts, migrations scripts, DI, logging, error envelope) whose every route sits behind token verification; unauthenticated calls are denied with no data. Closes FF-08 (scaffold wave first).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W0-01 | Toolchain: pyproject (Python 3.12, Poetry, black/ruff/pyright/pytest/import-linter/injector/alembic), Makefile (`setup`, `check`, `test`), pyright and pre-commit config, setup script, `.importlinter` layer contract | REQ-08 | — | `pyproject.toml` create<br>`Makefile` create<br>`pyrightconfig.json` create<br>`.importlinter` create<br>`.pre-commit-config.yaml` create<br>`scripts/setup_dev.sh` create<br>`.gitignore` modify | `make check` runs format, lint, types and layers targets and exits 0 on the skeleton; `make test` collects `tests/` excluding `tests/debug`, `tests/verify`, `tests/e2e`; `tests/config.yaml` is gitignored | command / `make check && make test` | exit 0 for both; import-linter reports the layer contract KEPT | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | python-tooling.mdc: black/ruff line length 100, pyright via pyrightconfig.json, `.venv` only; pyright starts `strict` (new service) | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-02 | App skeleton: `main.py`, `create_app()` composition root, settings, loguru setup, DI container, typed exception base and error envelope, health route | REQ-08 | TASK-W0-01 | `src/main.py` create<br>`src/app.py` create<br>`src/configs/app_settings.py` create<br>`src/logging/setup_logging.py` create<br>`src/di/container.py` create<br>`src/exceptions/base_exceptions.py` create<br>`src/api/health_routes.py` create<br>`tests/unit/test_app_startup.py` create | `create_app()` returns an app; `GET /health` returns 200 with an `ok` body; A raised `BaseAppException` subclass renders the standard error envelope with a stable code | command / `.venv/bin/pytest tests/unit/test_app_startup.py -q` | exit 0; health and error-envelope tests pass | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | architecture.mdc: thin main, single composition root; fail-fast.mdc: no defensive fallbacks; logging-loguru.mdc | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-03 | Token verification at the edge: platform `AuthMiddleware` (RS256, key from configuration), `AuthContext` model consuming `user_id` only; missing or invalid token denied | REQ-08 | TASK-W0-02 | `src/common/auth/auth_middleware.py` create<br>`src/models/auth_models.py` create<br>`tests/unit/auth/test_auth_middleware.py` create<br>`src/app.py` modify | Request without a token returns 401 envelope with no body data; Request with a bad signature or expired token returns 401; `AuthContext` exposes `user_id`; `tenant_id` and `role` are optional and no code path reads them | command / `.venv/bin/pytest tests/unit/auth/test_auth_middleware.py -q` | exit 0; 401 cases and user_id-only assertions pass | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | architecture.mdc JWT verification; pydantic-schemas.mdc: AuthContext in src/models | TDD §3.7 (FF-06): verify token, consume `user_id` only; premise D-1 verified in W1 | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-04 | Postgres foundation: pool/session factory service (`PostgresSessionFactory` protocol), declarative base, Alembic environment and migration scripts | REQ-37 | TASK-W0-01 | `src/infra_services/postgres_service.py` create<br>`src/database/postgres/schema/base.py` create<br>`postgres_migrations/env.py` create<br>`alembic.ini` create<br>`scripts/create_postgres_migration.sh` create<br>`scripts/run_postgres_migration.sh` create<br>`tests/unit/infra/test_postgres_service.py` create | Session factory opens and closes via the lifespan hook; a failed connection raises a typed error; `scripts/create_postgres_migration.sh` is executable and invokes Alembic `revision --autogenerate` | command / `.venv/bin/pytest tests/unit/infra/test_postgres_service.py -q && make check` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | infra-services.mdc: explicit lifecycle; database-migrations.mdc: revisions only via the create script, apply is human-owned; dependency-injection.mdc | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-05 | CI and test harness: real `ci` job (make check, make test), `tests/README.md` (commands, feature map, identities needed), `tests/config.yaml.example`, shared helpers (config loader, HTTP client, token acquisition, api_paths) | REQ-08 | TASK-W0-02 | `.github/workflows/ci.yml` modify<br>`tests/README.md` create<br>`tests/config.yaml.example` create<br>`tests/_helpers/config.py` create<br>`tests/_helpers/http_client.py` create<br>`tests/_helpers/tokens.py` create<br>`tests/_helpers/api_paths.py` create | CI job named `ci` runs `make check` and `make test` and no longer echoes a placeholder; `tests/README.md` states setup, check, test, the live verify command and the identity classes live runs need | review / PE reviews `.github/workflows/ci.yml` and `tests/README.md` against testing-verify-flows.mdc and python-tooling.mdc | workflow runs the two make targets; README commands match the Makefile and verify module names | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | testing-verify-flows.mdc: config.yaml.example + local config, `_helpers` not collected, real-IdP tokens by default | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-06 | Live prove of the authenticated edge: verify script and fixture pack; unauthenticated probe returns 401 with no project data | REQ-08 | TASK-W0-03, TASK-W0-05 | `tests/verify/verify_access.py` create<br>`tests/fixtures/cap-02-access/identities.example.json` create | `verify_access` prints PASS for: no token → 401, tampered token → 401; No response body of a denied call contains project fields | command / `.venv/bin/python -m tests.verify.verify_access` | exit 0; PASS lines for the unauthenticated and tampered-token probes | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_access` | — | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |
| TASK-W0-07 | As-built and README: create per-initiative as-built detail, add index row and `## Testing harness` section, document run/verify commands and the single-tenant token deviation | REQ-08 | TASK-W0-06 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` create<br>`docs/specification/as-built/implementation-status.md` modify<br>`README.md` modify | As-built detail lists W0 capabilities, verification and deferrals; the index row points to it; README states setup, check, test, run, and the §3.7 deviation | review / PE reviews the three docs against the W0 code on the same PR | docs match shipped behavior; no row claims unbuilt behavior | Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-07 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w0-scaffold-auth-edge` |

#### Files (W0)

| ID | Path | Action |
|----|------|--------|
| FILE-W0-01 | `pyproject.toml` | create |
| FILE-W0-02 | `Makefile` | create |
| FILE-W0-03 | `pyrightconfig.json` | create |
| FILE-W0-04 | `.importlinter` | create |
| FILE-W0-05 | `.pre-commit-config.yaml` | create |
| FILE-W0-06 | `scripts/setup_dev.sh` | create |
| FILE-W0-07 | `.gitignore` | modify |
| FILE-W0-08 | `src/main.py` | create |
| FILE-W0-09 | `src/app.py` | create |
| FILE-W0-10 | `src/configs/app_settings.py` | create |
| FILE-W0-11 | `src/logging/setup_logging.py` | create |
| FILE-W0-12 | `src/di/container.py` | create |
| FILE-W0-13 | `src/exceptions/base_exceptions.py` | create |
| FILE-W0-14 | `src/api/health_routes.py` | create |
| FILE-W0-15 | `tests/unit/test_app_startup.py` | create |
| FILE-W0-16 | `src/common/auth/auth_middleware.py` | create |
| FILE-W0-17 | `src/models/auth_models.py` | create |
| FILE-W0-18 | `tests/unit/auth/test_auth_middleware.py` | create |
| FILE-W0-19 | `src/app.py` | modify |
| FILE-W0-20 | `src/infra_services/postgres_service.py` | create |
| FILE-W0-21 | `src/database/postgres/schema/base.py` | create |
| FILE-W0-22 | `postgres_migrations/env.py` | create |
| FILE-W0-23 | `alembic.ini` | create |
| FILE-W0-24 | `scripts/create_postgres_migration.sh` | create |
| FILE-W0-25 | `scripts/run_postgres_migration.sh` | create |
| FILE-W0-26 | `tests/unit/infra/test_postgres_service.py` | create |
| FILE-W0-27 | `.github/workflows/ci.yml` | modify |
| FILE-W0-28 | `tests/README.md` | create |
| FILE-W0-29 | `tests/config.yaml.example` | create |
| FILE-W0-30 | `tests/_helpers/config.py` | create |
| FILE-W0-31 | `tests/_helpers/http_client.py` | create |
| FILE-W0-32 | `tests/_helpers/tokens.py` | create |
| FILE-W0-33 | `tests/_helpers/api_paths.py` | create |
| FILE-W0-34 | `tests/verify/verify_access.py` | create |
| FILE-W0-35 | `tests/fixtures/cap-02-access/identities.example.json` | create |
| FILE-W0-36 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | create |
| FILE-W0-37 | `docs/specification/as-built/implementation-status.md` | modify |
| FILE-W0-38 | `README.md` | modify |

#### Tests (W0)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W0-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | TASK-W0-02, TASK-W0-03, TASK-W0-04; REQ-08 |
| TEST-W0-I | integration/contract | N/A — no boundary exercised for real in W0 (Postgres first exercised in W1) | — |
| TEST-W0-L | live (smoke) | .venv/bin/python -m tests.verify.verify_access (human-run) | REQ-08 unauthenticated denial; CAP-02 edge |

#### Verification Coverage (W0)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-08 / unauthenticated or tampered token denied, no data | CAP-02 | TEST-W0-U | N/A | TEST-W0-L | N/A |  |

#### Live-verification intent (W0)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-02 |
| Fixture packs | `tests/fixtures/cap-02-access/identities.example.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | API process up locally; `make setup` done; app running locally with the test verification key configured; `tests/config.yaml` copied from the example |
| Safe test data | Synthetic tokens only; no directory or database data is read |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_access` |
| Expected observations | Script exits 0 and prints PASS for the no-token and tampered-token probes |
| Human look-ats | none — fully scriptable |
| Expected evidence | wave-accepted on tip |
| Cleanup | None — W0 writes no data |
| Stop conditions | Non-zero exit or any 2xx on an unauthenticated call → stop; do not start W1 |
| Overlap check (P15) | tests/verify absent (greenfield): no existing artifact to extend; new FILE warranted |

---

### Phase W1 — Identity, entitlement, tier projection and audit foundation

**GOAL-W1:** Every read surface returns exactly the caller's tier (ADR-001), computed per request from directory state and project data (ADR-003), with audit entries committing in the business transaction (ADR-004) and denials logged. Verifies directory assumptions A-1/A-9 first (D-1).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W1-01 | D-1 verification: against the real SSO/directory record token format, whether employment and admin-group state can be read per request, whether a batch call exists, and an exited test identity; record findings and chosen fallback | REQ-08, REQ-33 | — | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`tests/config.yaml.example` modify<br>`tests/_helpers/tokens.py` modify | Written D-1 record states token format (static-key JWT or not), per-request lookup feasibility, batch-lookup availability, and the named exited test identity; If a premise failed, the record names the TDD §9 fallback adopted (batched singles and/or token adapter in `infra_services/`) | review / PE reviews the D-1 section of the as-built detail before TASK-W1-02 starts | each of the four questions answered with evidence; fallback chosen where needed | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-003 accepted conditional on D-1 (TDD §9 row D-1); A-1, A-9 | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-02 | `DirectoryClientService`: `resolve_caller`, `resolve_many`, request-scoped memo, fail-closed typed error, no payload logging | REQ-07, REQ-08, REQ-33 | TASK-W1-01 | `src/infra_services/directory_client_service.py` create<br>`src/models/directory_models.py` create<br>`src/exceptions/directory_exceptions.py` create<br>`tests/unit/infra/test_directory_client_service.py` create<br>`tests/unit/infra/test_directory_contract.py` create | Unreachable or malformed directory response raises `DirectoryUnavailableError` and logs ERROR without payload; A second lookup of the same user inside one request does not call the directory again; a new request does; The same contract tests pass against the recorded fake; the real-directory run is recorded in the evidence file | command / `.venv/bin/pytest tests/unit/infra -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | infra-services.mdc; fail-fast.mdc; logging-loguru.mdc (no directory payloads) | ADR-003 option A; TDD §6 fail closed (Q-02) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-03 | Core schema and repositories: project (with `version`, confidential flag, status, back-filled marker, handover-completion timestamp), membership, ownership; migration generated via the create script | REQ-06, REQ-36 | — | `src/database/postgres/schema/project_schema.py` create<br>`src/database/postgres/schema/membership_schema.py` create<br>`src/database/postgres/repository/project_repository.py` create<br>`src/database/postgres/repository/membership_repository.py` create<br>`src/models/project_models.py` create<br>`postgres_migrations/env.py` modify<br>`tests/unit/database/test_project_repository.py` create | Repositories return full-detail Pydantic models, never ORM objects; A migration revision exists under `postgres_migrations/versions/` produced by `scripts/create_postgres_migration.sh` (path recorded in the evidence file); Repository integration test creates and reads a project against Postgres | command / `.venv/bin/pytest tests/unit/database/test_project_repository.py -q` | exit 0; Postgres integration cases pass | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | repository-pattern.mdc: ORM confined to repositories; database-migrations.mdc: script-created revision | ADR-005 (version column), FF-14/AF-3 (back-filled marker, handover-completion timestamp) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-04 | Audit and denial persistence: append-only audit table (privileges + trigger), `AuditRepository.append(session, …)`, `DenialRepository.record(…)` in its own transaction | REQ-37, REQ-38 | TASK-W1-03 | `src/database/postgres/schema/audit_schema.py` create<br>`src/database/postgres/repository/audit_repository.py` create<br>`src/database/postgres/repository/denial_repository.py` create<br>`src/models/audit_models.py` create<br>`src/exceptions/audit_exceptions.py` create<br>`tests/unit/database/test_audit_denial_repositories.py` create | Audit append failure raises `AuditWriteError` and the business transaction rolls back (fake session test); Postgres privilege test: UPDATE and DELETE on the audit table are rejected for the application role; A failed denial write logs ERROR and leaves the response unchanged | command / `.venv/bin/pytest tests/unit/database/test_audit_denial_repositories.py -q` | exit 0; privilege and rollback cases pass | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | repository-pattern.mdc: transactions owned by business services | ADR-004 option A; TDD §9 FF-04b (denial in own transaction) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-05 | `EntitlementService`: per-project tier from membership, ownership, leadership, admin flag and approval state; evaluated each request | REQ-06, REQ-07, REQ-08, REQ-33 | TASK-W1-02, TASK-W1-03 | `src/business_services/entitlement_service.py` create<br>`src/models/entitlement_models.py` create<br>`tests/unit/business_services/test_entitlement_matrix.py` create | Every viewer × project cell of the spec access matrix resolves to the expected tier; Exited or unknown caller never reaches `tier_for`; Membership change is reflected on the next call (no cross-request memo) | command / `.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q` | exit 0; one case per matrix row | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | architecture.mdc; dependency-injection.mdc | ADR-001, ADR-003 | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-06 | `TierProjectionService` and the three tier response models (Basic ⊂ Team ⊂ Commercial); sole constructor of tier types; masked-client descriptor substitution; import-linter contracts a–c; route-coverage test; no-admin-grant-route test | REQ-06, REQ-23, REQ-33 | TASK-W1-03 | `src/business_services/tier_projection_service.py` create<br>`src/models/project_models.py` modify<br>`.importlinter` modify<br>`tests/unit/business_services/test_tier_projection.py` create<br>`tests/unit/api/test_route_projection_coverage.py` create | Each tier type has exactly its field set; higher-tier fields are absent, not null; Route-coverage test fails when a project-returning route bypasses the projection; A test fails if any route grants or removes admin rights; `make layers` fails if `src.api` imports a full-detail model | command / `.venv/bin/pytest tests/unit/business_services/test_tier_projection.py tests/unit/api/test_route_projection_coverage.py -q && make check` | exit 0; field-set equality and route enumeration green | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-06 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | pydantic-schemas.mdc: models in src/models; strong-typing.mdc | ADR-001 option A (merge-gating tier-leak guard, TDD §5 / FF-09) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-07 | Record read and list routes through entitlement and projection; denial recorded for above-tier or exited/unauthenticated access | REQ-06, REQ-07, REQ-08, REQ-38 | TASK-W1-04, TASK-W1-05, TASK-W1-06 | `src/api/v1/project_read_routes.py` create<br>`src/business_services/project_read_service.py` create<br>`src/api/v1/__init__.py` modify<br>`tests/unit/api/test_project_read_routes.py` create | A Basic-only caller reading a project receives Basic fields only and one denial entry exists with caller, project, requested tier, time; Exited caller receives 401 and a denial entry; Directory failure returns denial and logs ERROR; no project data; Response `ETag` carries the project version | command / `.venv/bin/pytest tests/unit/api/test_project_read_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-07 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | http-api-conventions.mdc; architecture.mdc: routes call business services only | ADR-001, ADR-003, ADR-004 (FF-04b) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-08 | Admin-only audit read operation (CTR-01 addition, TDD §3.6) | REQ-37 | TASK-W1-04, TASK-W1-05 | `src/api/v1/audit_routes.py` create<br>`src/business_services/audit_read_service.py` create<br>`tests/unit/api/test_audit_routes.py` create | Admin receives entries filtered by project, event type, actor and time range with paging; non-admin receives 403 and a denial entry; No route allows editing or deleting an audit entry | command / `.venv/bin/pytest tests/unit/api/test_audit_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-08 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | TDD §3.6 / S-1: operation named in CTR-01 by spec revision before spec merge (precondition) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-09 | Live prove of tier enforcement on read surfaces: Basic-only probe on record and list, member probe, exited-identity probe; seed helper and fixture pack | REQ-06, REQ-07, REQ-08, REQ-37 | TASK-W1-07, TASK-W1-08 | `tests/verify/verify_access.py` modify<br>`tests/fixtures/cap-02-access/seed_projects.json` create<br>`tests/_helpers/seed.py` create | Basic-only identity reading a seeded project receives no Team or Commercial field on record and list; A member is delivered Team on the member project and Basic on another, and a membership change shows on the next request; Exited test identity is denied on every probe; An audit entry is readable by an admin identity for a seeded audited change | command / `.venv/bin/python -m tests.verify.verify_access` | exit 0; PASS lines for each probe | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_access` | — | — | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| TASK-W1-10 | As-built update: W1 capabilities, D-1 outcome, tier-guard tests, live coverage pointer | REQ-06 | TASK-W1-09 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W1 behavior and the D-1 outcome; the index row is overwritten in place, no new table | review / PE reviews docs against W1 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-10 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W1-02 | `tests/config.yaml.example` | modify |
| FILE-W1-03 | `tests/_helpers/tokens.py` | modify |
| FILE-W1-04 | `src/infra_services/directory_client_service.py` | create |
| FILE-W1-05 | `src/models/directory_models.py` | create |
| FILE-W1-06 | `src/exceptions/directory_exceptions.py` | create |
| FILE-W1-07 | `tests/unit/infra/test_directory_client_service.py` | create |
| FILE-W1-08 | `tests/unit/infra/test_directory_contract.py` | create |
| FILE-W1-09 | `src/database/postgres/schema/project_schema.py` | create |
| FILE-W1-10 | `src/database/postgres/schema/membership_schema.py` | create |
| FILE-W1-11 | `src/database/postgres/repository/project_repository.py` | create |
| FILE-W1-12 | `src/database/postgres/repository/membership_repository.py` | create |
| FILE-W1-13 | `src/models/project_models.py` | create |
| FILE-W1-14 | `postgres_migrations/env.py` | modify |
| FILE-W1-15 | `tests/unit/database/test_project_repository.py` | create |
| FILE-W1-16 | `src/database/postgres/schema/audit_schema.py` | create |
| FILE-W1-17 | `src/database/postgres/repository/audit_repository.py` | create |
| FILE-W1-18 | `src/database/postgres/repository/denial_repository.py` | create |
| FILE-W1-19 | `src/models/audit_models.py` | create |
| FILE-W1-20 | `src/exceptions/audit_exceptions.py` | create |
| FILE-W1-21 | `tests/unit/database/test_audit_denial_repositories.py` | create |
| FILE-W1-22 | `src/business_services/entitlement_service.py` | create |
| FILE-W1-23 | `src/models/entitlement_models.py` | create |
| FILE-W1-24 | `tests/unit/business_services/test_entitlement_matrix.py` | create |
| FILE-W1-25 | `src/business_services/tier_projection_service.py` | create |
| FILE-W1-26 | `src/models/project_models.py` | modify |
| FILE-W1-27 | `.importlinter` | modify |
| FILE-W1-28 | `tests/unit/business_services/test_tier_projection.py` | create |
| FILE-W1-29 | `tests/unit/api/test_route_projection_coverage.py` | create |
| FILE-W1-30 | `src/api/v1/project_read_routes.py` | create |
| FILE-W1-31 | `src/business_services/project_read_service.py` | create |
| FILE-W1-32 | `src/api/v1/__init__.py` | modify |
| FILE-W1-33 | `tests/unit/api/test_project_read_routes.py` | create |
| FILE-W1-34 | `src/api/v1/audit_routes.py` | create |
| FILE-W1-35 | `src/business_services/audit_read_service.py` | create |
| FILE-W1-36 | `tests/unit/api/test_audit_routes.py` | create |
| FILE-W1-37 | `tests/verify/verify_access.py` | modify |
| FILE-W1-38 | `tests/fixtures/cap-02-access/seed_projects.json` | create |
| FILE-W1-39 | `tests/_helpers/seed.py` | create |
| FILE-W1-40 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W1-41 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) incl. entitlement matrix, tier projection, route coverage | REQ-06, 07, 08, 23, 33, 37, 38 |
| TEST-W1-I | integration/contract | Postgres (repositories, privilege test); Directory contract test against recorded fake and once against the real directory | REQ-07, 08, 37, 38 |
| TEST-W1-L | live (smoke) | .venv/bin/python -m tests.verify.verify_access (human-run) | CAP-02 tier probes on record and list |

#### Verification Coverage (W1)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-06 / only caller-tier fields returned | CAP-02 | TEST-W1-U | TEST-W1-I | TEST-W1-L | N/A | matrix cells in unit; one Basic-only probe live |
| REQ-07 / entitlement per request | CAP-02 | TEST-W1-U | TEST-W1-I | TEST-W1-L | N/A |  |
| REQ-08 / only current employees | CAP-02 | TEST-W1-U | TEST-W1-I | TEST-W1-L | N/A | needs exited test identity (D-1) |
| REQ-33 / admin rights follow SSO group only | — | TEST-W1-U | N/A | N/A | N/A | inspection: no grant route |
| REQ-37 / audited events durable, admin-readable | CAP-02 | TEST-W1-U | TEST-W1-I | TEST-W1-L | N/A | event coverage grows per wave |
| REQ-38 / denials logged | — | TEST-W1-U | TEST-W1-I | N/A | N/A | spec evidence: unit |
| REQ-23 / descriptor in place of client name | — | TEST-W1-U | N/A | N/A | N/A | projection support; live in W3/W6 |

#### Live-verification intent (W1)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-02 |
| Fixture packs | `tests/fixtures/cap-02-access/seed_projects.json`, `tests/fixtures/cap-02-access/identities.example.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; Org SSO/directory test tenant reachable; Test identities per tier class exist (Basic-only, member, admin, exited) and tokens obtainable per D-1; Migrations applied by a human via `scripts/run_postgres_migration.sh head` |
| Safe test data | Seeded synthetic projects prefixed `SMOKE-`; synthetic members only |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_access` against the local stack |
| Expected observations | Exit 0; PASS for Basic-only record, list, member vs non-member, exited identity, admin audit read |
| Human look-ats | `Audit table → rows for the seeded audited change` → `Entries carry actor, time, event type, project` |
| Expected evidence | wave-accepted on tip |
| Cleanup | Remove `SMOKE-` projects and memberships via the seed helper teardown |
| Stop conditions | Any Team or Commercial field in a Basic-only response → stop immediately; do not continue to W2 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-02` → only `verify_access.py` (W0). Extended (modify) rather than a new FILE |

---

### Phase W2 — Maintained value lists and value requests

**GOAL-W2:** Admins maintain domain, industry and tech-stack lists (add, rename, retire, merge with replacement); owners request missing values and read the outcome (CAP-08, J-10).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W2-01 | Value-list schema, repository and models (unique names, retired flag, request records with status) | REQ-25, REQ-26, REQ-27 | — | `src/database/postgres/schema/value_list_schema.py` create<br>`src/database/postgres/repository/value_list_repository.py` create<br>`src/models/value_list_models.py` create<br>`tests/unit/database/test_value_list_repository.py` create | Duplicate name insert is rejected and the existing value identified; Empty list state is valid; A migration revision is generated by the create script | command / `.venv/bin/pytest tests/unit/database/test_value_list_repository.py -q` | exit 0; Postgres cases pass | Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | repository-pattern.mdc; database-migrations.mdc | — | `feature/INIT-PROJCAT-001-w2-value-lists` |
| TASK-W2-02 | `ValueListService`: add, rename, retire and merge with mandatory replacement (each project carries the replacement once), request, decide, read status; audit entries for retire and merge | REQ-26, REQ-27, REQ-28, REQ-37 | TASK-W2-01 | `src/business_services/value_list_service.py` create<br>`tests/unit/business_services/test_value_list_service.py` create | Retire or merge of a value in use without a replacement is rejected; Affected projects carry the replacement exactly once and filter by it returns them; Rejected request reads `rejected` and the project keeps its value; Retire/merge audit entry committed in the same transaction | command / `.venv/bin/pytest tests/unit/business_services/test_value_list_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-004: audit in the business transaction | `feature/INIT-PROJCAT-001-w2-value-lists` |
| TASK-W2-03 | Value-list routes: list, add/rename/retire/merge (admin), request (owner), decide (admin), request status (requester) | REQ-25, REQ-26, REQ-27, REQ-28 | TASK-W2-02 | `src/api/v1/value_list_routes.py` create<br>`tests/unit/api/test_value_list_routes.py` create | Non-admin list changes return 403; owner can request and read only their own request's status; admin sees pending requests with requester | command / `.venv/bin/pytest tests/unit/api/test_value_list_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | http-api-conventions.mdc: body models for writes | — | `feature/INIT-PROJCAT-001-w2-value-lists` |
| TASK-W2-04 | Live prove of value lists and requests (J-10) | REQ-25, REQ-26, REQ-27, REQ-28 | TASK-W2-03 | `tests/verify/verify_value_lists.py` create<br>`tests/fixtures/cap-08-value-lists/lists.json` create<br>`tests/fixtures/j-10-value-request/request_flow.json` create | Seed-and-use from an empty list state succeeds; Rename shows on a project using the value; merge moves projects to the replacement; owner request approved → value choosable, rejected → status `rejected` | command / `.venv/bin/python -m tests.verify.verify_value_lists` | exit 0; PASS per flow | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_value_lists` | — | — | `feature/INIT-PROJCAT-001-w2-value-lists` |
| TASK-W2-05 | As-built update for W2 | REQ-25 | TASK-W2-04 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W2 behavior; index row overwritten in place | review / PE reviews docs against W2 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w2-value-lists` |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/database/postgres/schema/value_list_schema.py` | create |
| FILE-W2-02 | `src/database/postgres/repository/value_list_repository.py` | create |
| FILE-W2-03 | `src/models/value_list_models.py` | create |
| FILE-W2-04 | `tests/unit/database/test_value_list_repository.py` | create |
| FILE-W2-05 | `src/business_services/value_list_service.py` | create |
| FILE-W2-06 | `tests/unit/business_services/test_value_list_service.py` | create |
| FILE-W2-07 | `src/api/v1/value_list_routes.py` | create |
| FILE-W2-08 | `tests/unit/api/test_value_list_routes.py` | create |
| FILE-W2-09 | `tests/verify/verify_value_lists.py` | create |
| FILE-W2-10 | `tests/fixtures/cap-08-value-lists/lists.json` | create |
| FILE-W2-11 | `tests/fixtures/j-10-value-request/request_flow.json` | create |
| FILE-W2-12 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W2-13 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | REQ-25–28, 37 |
| TEST-W2-I | integration/contract | Postgres (unique name, merge reassignment) | REQ-26, 27 |
| TEST-W2-L | live (smoke) | .venv/bin/python -m tests.verify.verify_value_lists (human-run) | CAP-08, J-10 |

#### Verification Coverage (W2)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-25 / only current list values; cardinality | CAP-08 | TEST-W2-U | N/A | TEST-W2-L | N/A | enforcement on project save lands in W3 |
| REQ-26 / add, rename, retire, merge | CAP-08, J-10 | TEST-W2-U | TEST-W2-I | TEST-W2-L | N/A |  |
| REQ-27 / replacement on retire or merge | CAP-08 | TEST-W2-U | TEST-W2-I | TEST-W2-L | N/A |  |
| REQ-28 / request, approve, reject, status | CAP-08, J-10 | TEST-W2-U | N/A | TEST-W2-L | N/A |  |

#### Live-verification intent (W2)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-08, J-10 |
| Fixture packs | `tests/fixtures/cap-08-value-lists/lists.json`, `tests/fixtures/j-10-value-request/request_flow.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; Admin and owner test identities with tokens; Migrations applied to head by a human |
| Safe test data | List values prefixed `SMOKE-` |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_value_lists` |
| Expected observations | Exit 0; PASS for add, duplicate rejection, rename, retire/merge with replacement, request approve and reject |
| Human look-ats | none — fully scriptable |
| Expected evidence | wave-accepted on tip |
| Cleanup | Delete `SMOKE-` values and requests via the helper teardown |
| Stop conditions | Retire without replacement accepted, or a project left without a value → stop; do not start W3 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-08` → none; new FILE warranted (distinct capability) |

---

### Phase W3 — Project records: create, edit, back-fill, planned end date, links, masking, conflicts

**GOAL-W3:** Admins and owners create and maintain records with mandatory-field, date and list validation; every write is permission-checked, version-checked and audited; confidential projects show only the descriptor to Basic viewers (CAP-01, CAP-07, J-01).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W3-01 | Write models and validation: mandatory fields with approximate/unknown markers, date rules, list-value and cardinality checks, confidential-requires-descriptor | REQ-02, REQ-04, REQ-22, REQ-25 | — | `src/models/project_write_models.py` create<br>`tests/unit/models/test_project_write_models.py` create | Missing mandatory fields are each named in the structured 422 detail; An approximate/unknown date marker satisfies presence; Actual end before start, planned end before start rejected; planned end in the past accepted; Confidential flag without descriptor rejected; industry exactly one, domain and tech stack one or more | command / `.venv/bin/pytest tests/unit/models/test_project_write_models.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | pydantic-schemas.mdc | — | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-02 | Compare-and-set update and planned-end-date history: `update_if_version`, history table, migration | REQ-05, REQ-36 | — | `src/database/postgres/schema/planned_end_history_schema.py` create<br>`src/database/postgres/repository/project_repository.py` modify<br>`src/exceptions/conflict_exceptions.py` create<br>`tests/unit/database/test_conflict_marker.py` create | Two sessions updating from the same version: first commits, second raises `ConflictError` and stored data is the first save; Version increments inside every committed write; Each planned-end change stores previous date, actor and time | command / `.venv/bin/pytest tests/unit/database/test_conflict_marker.py -q` | exit 0; two-session Postgres case passes | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-005 option A | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-03 | `ProjectService` writes: create, edit, back-fill (back-filled marker), owner-or-admin permission, last-edited-by/time, Commercial edit restricted to leadership or approved owner, audit for Commercial change, confidential flag change and planned-end-date change | REQ-01, REQ-03, REQ-04, REQ-05, REQ-24, REQ-37 | TASK-W3-01, TASK-W3-02 | `src/business_services/project_service.py` create<br>`tests/unit/business_services/test_project_service.py` create | Non-owner non-admin edit rejected with 403, record unchanged and denial logged; Admin edit saved with last-edited-by; Commercial fields not editable by a non-leadership admin; Back-fill creates a past record with the marker and final team; Audit entry commits with the change; audit failure rolls the change back | command / `.venv/bin/pytest tests/unit/business_services/test_project_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-004, ADR-005 | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-04 | Links: add, edit, remove labelled links (stored only), delivered at Team tier | REQ-31 | TASK-W3-03 | `src/database/postgres/schema/link_schema.py` create<br>`src/database/postgres/repository/link_repository.py` create<br>`src/business_services/link_service.py` create<br>`tests/unit/business_services/test_link_service.py` create | Owner or admin can manage links; other callers get 403; The service never dereferences a link target | command / `.venv/bin/pytest tests/unit/business_services/test_link_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-05 | Write routes: create, edit, back-fill, planned-end-date change, link routes; `If-Match` required (428 when missing, 412 on conflict) and `ETag` returned | REQ-01, REQ-02, REQ-03, REQ-05, REQ-31, REQ-36 | TASK-W3-03, TASK-W3-04 | `src/api/v1/project_write_routes.py` create<br>`src/api/v1/link_routes.py` create<br>`tests/unit/api/test_project_write_routes.py` create | Stale `If-Match` returns 412 with a stable conflict code; absent returns 428; Read after conflict returns the first save and a fresh ETag; Route-coverage test from W1 still passes with the new routes | command / `.venv/bin/pytest tests/unit/api -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | http-api-conventions.mdc: PUT/PATCH body models only | ADR-005: 412/428 mapping | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-06 | Confidential-client masking test suite across record read and list, and the planned-end-date delivery rule at Team tier | REQ-22, REQ-23, REQ-05 | TASK-W3-05 | `tests/unit/business_services/test_confidential_masking.py` create | Basic-only viewer receives the descriptor and the real client name is absent from every response body and derived text; Planned-end-date history is absent at Basic and present at Team | command / `.venv/bin/pytest tests/unit/business_services/test_confidential_masking.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-06 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | PM-1 default: real client name at Team and above (one projection row if PM changes it) | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-07 | Live prove of record maintenance (J-01): admin create and back-fill from list values, owner edit, conflict, confidential masking for a Basic-only viewer | REQ-01, REQ-03, REQ-04, REQ-05, REQ-23, REQ-24, REQ-36 | TASK-W3-06 | `tests/verify/verify_records.py` create<br>`tests/fixtures/cap-01-records/records.json` create<br>`tests/fixtures/j-01-backfill/backfill.json` create | Admin creates an active record and a back-filled past record; both listed to an employee at Basic tier; Second save with a stale `If-Match` gets 412 and the first save persists; Confidential record shows the descriptor to a Basic-only identity | command / `.venv/bin/python -m tests.verify.verify_records` | exit 0; PASS per probe | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_records` | — | — | `feature/INIT-PROJCAT-001-w3-project-records` |
| TASK-W3-08 | As-built update for W3 | REQ-01 | TASK-W3-07 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W3 behavior; index row overwritten in place | review / PE reviews docs against W3 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-08 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w3-project-records` |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/models/project_write_models.py` | create |
| FILE-W3-02 | `tests/unit/models/test_project_write_models.py` | create |
| FILE-W3-03 | `src/database/postgres/schema/planned_end_history_schema.py` | create |
| FILE-W3-04 | `src/database/postgres/repository/project_repository.py` | modify |
| FILE-W3-05 | `src/exceptions/conflict_exceptions.py` | create |
| FILE-W3-06 | `tests/unit/database/test_conflict_marker.py` | create |
| FILE-W3-07 | `src/business_services/project_service.py` | create |
| FILE-W3-08 | `tests/unit/business_services/test_project_service.py` | create |
| FILE-W3-09 | `src/database/postgres/schema/link_schema.py` | create |
| FILE-W3-10 | `src/database/postgres/repository/link_repository.py` | create |
| FILE-W3-11 | `src/business_services/link_service.py` | create |
| FILE-W3-12 | `tests/unit/business_services/test_link_service.py` | create |
| FILE-W3-13 | `src/api/v1/project_write_routes.py` | create |
| FILE-W3-14 | `src/api/v1/link_routes.py` | create |
| FILE-W3-15 | `tests/unit/api/test_project_write_routes.py` | create |
| FILE-W3-16 | `tests/unit/business_services/test_confidential_masking.py` | create |
| FILE-W3-17 | `tests/verify/verify_records.py` | create |
| FILE-W3-18 | `tests/fixtures/cap-01-records/records.json` | create |
| FILE-W3-19 | `tests/fixtures/j-01-backfill/backfill.json` | create |
| FILE-W3-20 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W3-21 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | REQ-01–05, 22–25, 31, 36 |
| TEST-W3-I | integration/contract | Postgres (compare-and-set with two sessions) | REQ-36, REQ-05 |
| TEST-W3-L | live (smoke) | .venv/bin/python -m tests.verify.verify_records (human-run) | CAP-01, CAP-07, J-01 |

#### Verification Coverage (W3)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-01 / admin creates record | CAP-01, J-01 | TEST-W3-U | N/A | TEST-W3-L | N/A |  |
| REQ-02 / mandatory field rejection | — | TEST-W3-U | N/A | N/A | N/A | spec evidence: unit |
| REQ-03 / owner edits at all tiers | CAP-01 | TEST-W3-U | N/A | TEST-W3-L | N/A |  |
| REQ-04 / back-fill | J-01 | TEST-W3-U | N/A | TEST-W3-L | N/A |  |
| REQ-05 / planned end date kept in history | CAP-01 | TEST-W3-U | TEST-W3-I | TEST-W3-L | N/A | J-08 live in W7 |
| REQ-22 / confidential needs descriptor | — | TEST-W3-U | N/A | N/A | N/A | spec evidence: unit |
| REQ-23 / descriptor only at Basic | CAP-07 | TEST-W3-U | N/A | TEST-W3-L | N/A | search masking in W6 |
| REQ-24 / admin edits Basic and Team | CAP-01 | TEST-W3-U | N/A | TEST-W3-L | N/A |  |
| REQ-25 / only list values, cardinality | CAP-08 | TEST-W3-U | N/A | N/A | N/A | live in W2 |
| REQ-31 / links | — | TEST-W3-U | N/A | N/A | N/A | spec evidence: unit |
| REQ-36 / conflict, first save kept | CAP-01 | TEST-W3-U | TEST-W3-I | TEST-W3-L | N/A |  |

#### Live-verification intent (W3)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-01, CAP-07, J-01 |
| Fixture packs | `tests/fixtures/cap-01-records/records.json`, `tests/fixtures/j-01-backfill/backfill.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; W2 value lists seeded by the script; Admin, owner and Basic-only test identities; Migrations applied to head by a human |
| Safe test data | Projects prefixed `SMOKE-`; confidential client name is a synthetic string |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_records` |
| Expected observations | Exit 0; PASS for create, back-fill, owner edit, stale-ETag 412, descriptor for Basic-only viewer |
| Human look-ats | none — fully scriptable |
| Expected evidence | wave-accepted on tip |
| Cleanup | Remove `SMOKE-` projects via the seed helper teardown |
| Stop conditions | Real client name visible to the Basic-only identity, or a stale save accepted → stop; do not start W4 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-01` and `--journey J-01` → none; CAP-07 → none. New FILE warranted |

---

### Phase W4 — Team membership, closure handover and final team

**GOAL-W4:** Owners add and roll off members; closing requires a complete handover; active members become the final team and keep Team access while employed; closed-project team changes are audited (CAP-03, CAP-04; J-03, J-04, J-05). Adds employee lookup (TDD §3.6).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W4-01 | Employee lookup operation: name fragment → employee id and display name, current employees only; used to name members, successors and custodians | REQ-10 | — | `src/business_services/employee_lookup_service.py` create<br>`src/api/v1/employee_routes.py` create<br>`src/infra_services/directory_client_service.py` modify<br>`src/models/directory_models.py` modify<br>`tests/unit/api/test_employee_routes.py` create | Response carries only employee id and display name; exited people never appear; Directory failure returns denial, no data | command / `.venv/bin/pytest tests/unit/api/test_employee_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | TDD §3.6 / S-1: spec/PM confirmation before spec merge is a precondition for this task | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |
| TASK-W4-02 | Membership service: add member with role and optional responsibilities; roll off with team history (role, start/end); entitlement reflects both on next request | REQ-10, REQ-11 | TASK-W4-01 | `src/business_services/membership_service.py` create<br>`src/database/postgres/schema/membership_schema.py` modify<br>`src/database/postgres/repository/membership_repository.py` modify<br>`tests/unit/business_services/test_membership_service.py` create | Added person gets Team on the next request; rolled-off person reads at the tier the matrix still gives; Team history row carries role and start/end dates; Non-owner non-admin add or roll-off rejected | command / `.venv/bin/pytest tests/unit/business_services/test_membership_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-001 (entitlement drives tier) | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |
| TASK-W4-03 | Closure and handover: closure-handover schema, completeness gate, status past with actual end date and last planned end date kept, final team set, handover-completion timestamp, edit rules (no mandatory field emptied, no delete), post-closure final-team add/remove, all audited | REQ-09, REQ-12, REQ-03, REQ-37 | TASK-W4-02 | `src/database/postgres/schema/handover_schema.py` create<br>`src/database/postgres/repository/handover_repository.py` create<br>`src/business_services/handover_service.py` create<br>`src/models/handover_models.py` create<br>`tests/unit/business_services/test_handover_service.py` create | Close with a missing handover field is rejected naming each field and status is unchanged; Successful close makes active members the final team, status past, planned end date retained; Emptying a mandatory handover field is rejected; no delete operation exists; each edit audit-logged with before/after; Adding a final-team member grants Team and removing revokes it on the next request; exited person has no access whatever the final team says | command / `.venv/bin/pytest tests/unit/business_services/test_handover_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-004: audit and change in one transaction; ADR-005: close is a versioned write | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |
| TASK-W4-04 | Routes: members, roll-off, handover submit/edit, close, final-team add/remove | REQ-09, REQ-10, REQ-11, REQ-12 | TASK-W4-03 | `src/api/v1/team_routes.py` create<br>`src/api/v1/handover_routes.py` create<br>`tests/unit/api/test_team_handover_routes.py` create | Close route requires `If-Match`; routes pass through projection (route-coverage test green) | command / `.venv/bin/pytest tests/unit/api -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |
| TASK-W4-05 | Live prove of team and closure journeys (J-03, J-04, J-05) | REQ-09, REQ-10, REQ-11, REQ-12 | TASK-W4-04 | `tests/verify/verify_team.py` create<br>`tests/fixtures/cap-03-team/team_flow.json` create<br>`tests/fixtures/j-04-closure/closure_flow.json` create | Owner adds a joiner who then reads at Team; member of two projects gets Team on both and Basic elsewhere; Roll-off drops the member to Basic on the next request; Close with incomplete handover rejected; complete close makes the final team keep Team; removing a final-team member revokes Team | command / `.venv/bin/python -m tests.verify.verify_team` | exit 0; PASS per journey | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_team` | — | — | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |
| TASK-W4-06 | As-built update for W4 | REQ-10 | TASK-W4-05 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W4 behavior; index row overwritten in place | review / PE reviews docs against W4 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-06 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w4-team-closure-handover` |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/business_services/employee_lookup_service.py` | create |
| FILE-W4-02 | `src/api/v1/employee_routes.py` | create |
| FILE-W4-03 | `src/infra_services/directory_client_service.py` | modify |
| FILE-W4-04 | `src/models/directory_models.py` | modify |
| FILE-W4-05 | `tests/unit/api/test_employee_routes.py` | create |
| FILE-W4-06 | `src/business_services/membership_service.py` | create |
| FILE-W4-07 | `src/database/postgres/schema/membership_schema.py` | modify |
| FILE-W4-08 | `src/database/postgres/repository/membership_repository.py` | modify |
| FILE-W4-09 | `tests/unit/business_services/test_membership_service.py` | create |
| FILE-W4-10 | `src/database/postgres/schema/handover_schema.py` | create |
| FILE-W4-11 | `src/database/postgres/repository/handover_repository.py` | create |
| FILE-W4-12 | `src/business_services/handover_service.py` | create |
| FILE-W4-13 | `src/models/handover_models.py` | create |
| FILE-W4-14 | `tests/unit/business_services/test_handover_service.py` | create |
| FILE-W4-15 | `src/api/v1/team_routes.py` | create |
| FILE-W4-16 | `src/api/v1/handover_routes.py` | create |
| FILE-W4-17 | `tests/unit/api/test_team_handover_routes.py` | create |
| FILE-W4-18 | `tests/verify/verify_team.py` | create |
| FILE-W4-19 | `tests/fixtures/cap-03-team/team_flow.json` | create |
| FILE-W4-20 | `tests/fixtures/j-04-closure/closure_flow.json` | create |
| FILE-W4-21 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W4-22 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | REQ-03, 09–12, 37 |
| TEST-W4-I | integration/contract | Postgres (membership and final-team entitlement queries) | REQ-09, 11 |
| TEST-W4-L | live (smoke) | .venv/bin/python -m tests.verify.verify_team (human-run) | CAP-03, CAP-04, J-03, J-04, J-05 |

#### Verification Coverage (W4)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-09 / final team keeps Team | CAP-02, CAP-04, J-04 | TEST-W4-U | TEST-W4-I | TEST-W4-L | N/A |  |
| REQ-10 / add member with role | CAP-03, J-03 | TEST-W4-U | N/A | TEST-W4-L | N/A |  |
| REQ-11 / roll-off history and revocation | CAP-04, J-05 | TEST-W4-U | TEST-W4-I | TEST-W4-L | N/A |  |
| REQ-12 / closure gate | CAP-04, J-04 | TEST-W4-U | N/A | TEST-W4-L | N/A |  |

#### Live-verification intent (W4)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-03, CAP-04, J-03, J-04, J-05 |
| Fixture packs | `tests/fixtures/cap-03-team/team_flow.json`, `tests/fixtures/j-04-closure/closure_flow.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; Directory test tenant reachable; Owner, joiner, second-project member, admin identities with tokens |
| Safe test data | Projects prefixed `SMOKE-`; synthetic handover text |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_team` |
| Expected observations | Exit 0; PASS for J-03, J-04 and J-05 steps incl. incomplete-handover rejection |
| Human look-ats | none — fully scriptable |
| Expected evidence | wave-accepted on tip |
| Cleanup | Remove `SMOKE-` projects, members and handovers via the helper teardown (handover rows via direct teardown only; the service has no delete) |
| Stop conditions | Rolled-off member still reads Team on the next request, or close succeeds with a missing field → stop; do not start W5 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-03` / `--capability CAP-04` / `--journey J-03\|J-04\|J-05` → none (J-06 is W5). New FILE warranted |

---

### Phase W5 — Ownership, custodians, leadership and Commercial-access approval

**GOAL-W5:** Ownership never lapses (successor, reassignment, custodian, admin-completed handover); leadership is granted and revoked with audit; an admin who owns or is custodian gets Commercial only after leadership approval, with requests raised, listed, decided and withdrawn per spec (J-06, J-09).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W5-01 | Ownership service: owner hands over with named successor, owner or admin reassigns, custodian assignment, admin completes closure/roll-off handover on behalf; current-employee checks; previous-owner tier rules; audit | REQ-13, REQ-14, REQ-30, REQ-37 | — | `src/business_services/ownership_service.py` create<br>`tests/unit/business_services/test_ownership_service.py` create | Successor or new owner who is not a current employee is rejected; Previous owner loses Commercial, keeps Team only while an active member (or in the final team on a closed project) and stays in team history; Admin-completed handover is recorded as done by the admin on the person's behalf and the record always has an owner; Reassignment and admin-completed handover write audit entries | command / `.venv/bin/pytest tests/unit/business_services/test_ownership_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-003 (resolve_many for employment), ADR-004 | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-02 | Commercial-access approval: request schema and repository, request raised on the REQ-29 triggers, list/approve/deny/re-raise, withdrawal rules, entitlement withholds Commercial from an admin owner/custodian until approved; leadership may edit Commercial while pending or denied | REQ-29, REQ-35, REQ-37 | TASK-W5-01 | `src/database/postgres/schema/access_request_schema.py` create<br>`src/database/postgres/repository/access_request_repository.py` create<br>`src/business_services/access_request_service.py` create<br>`src/business_services/entitlement_service.py` modify<br>`tests/unit/business_services/test_access_request_service.py` create | Admin made owner/custodian is delivered no Commercial field until a leadership user approves; Pending request is withdrawn (audited with reason) when the admin stops being owner/custodian, stops being admin or gains leadership, and cannot then be approved; Denied request can be re-raised by the admin owner; approval and denial audit-logged | command / `.venv/bin/pytest tests/unit/business_services/test_access_request_service.py -q` | exit 0; migration generated via create script | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-001 (Commercial is projection of tier), ADR-004 | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-03 | Leadership role: grant and revoke by admin with audit; revocation from an admin owner/custodian raises a request; admin status read from the directory group only | REQ-32, REQ-33, REQ-37 | TASK-W5-02 | `src/business_services/leadership_service.py` create<br>`src/database/postgres/schema/leadership_schema.py` create<br>`src/database/postgres/repository/leadership_repository.py` create<br>`tests/unit/business_services/test_leadership_service.py` create | Next request after grant or revoke reflects the new tier; Revoking leadership from an admin owner/custodian raises a pending request; No operation grants or removes admin rights | command / `.venv/bin/pytest tests/unit/business_services/test_leadership_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-003 (admin flag from directory group) | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-04 | Routes: hand over / reassign ownership, assign custodian, complete handover on behalf, Commercial-access list/approve/deny/re-raise, leadership grant/revoke | REQ-13, REQ-14, REQ-29, REQ-30, REQ-32, REQ-35 | TASK-W5-03 | `src/api/v1/ownership_routes.py` create<br>`src/api/v1/access_request_routes.py` create<br>`src/api/v1/leadership_routes.py` create<br>`tests/unit/api/test_ownership_access_routes.py` create | Only leadership lists and decides requests (403 + denial otherwise); Route-coverage and no-admin-grant tests still pass | command / `.venv/bin/pytest tests/unit/api -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-05 | Entitlement matrix extension: admin-without-leadership owner/custodian approval states, previous-owner and final-team rules, leadership revocation takes effect next request | REQ-29, REQ-13, REQ-30 | TASK-W5-04 | `tests/unit/business_services/test_entitlement_matrix.py` modify | Each approval state (none, pending, approved, denied, withdrawn) × viewer role cell asserts the delivered tier | command / `.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-06 | Live prove of ownership and Commercial access (J-06, J-09) | REQ-13, REQ-14, REQ-29, REQ-30, REQ-35 | TASK-W5-05 | `tests/verify/verify_ownership.py` create<br>`tests/fixtures/j-06-ownership/ownership_flow.json` create<br>`tests/fixtures/j-09-commercial-access/access_flow.json` create | Outgoing owner names a successor and the successor is owner; an exited-owner project gets a custodian and admin-completed handover; Admin custodian without leadership receives no Commercial; after leadership approval receives it; Leadership reads all tiers; admin reads Basic and Team | command / `.venv/bin/python -m tests.verify.verify_ownership` | exit 0; PASS per journey | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_ownership` | — | — | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |
| TASK-W5-07 | As-built update for W5 | REQ-29 | TASK-W5-06 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W5 behavior; index row overwritten in place | review / PE reviews docs against W5 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-07 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w5-ownership-leadership-commercial` |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/business_services/ownership_service.py` | create |
| FILE-W5-02 | `tests/unit/business_services/test_ownership_service.py` | create |
| FILE-W5-03 | `src/database/postgres/schema/access_request_schema.py` | create |
| FILE-W5-04 | `src/database/postgres/repository/access_request_repository.py` | create |
| FILE-W5-05 | `src/business_services/access_request_service.py` | create |
| FILE-W5-06 | `src/business_services/entitlement_service.py` | modify |
| FILE-W5-07 | `tests/unit/business_services/test_access_request_service.py` | create |
| FILE-W5-08 | `src/business_services/leadership_service.py` | create |
| FILE-W5-09 | `src/database/postgres/schema/leadership_schema.py` | create |
| FILE-W5-10 | `src/database/postgres/repository/leadership_repository.py` | create |
| FILE-W5-11 | `tests/unit/business_services/test_leadership_service.py` | create |
| FILE-W5-12 | `src/api/v1/ownership_routes.py` | create |
| FILE-W5-13 | `src/api/v1/access_request_routes.py` | create |
| FILE-W5-14 | `src/api/v1/leadership_routes.py` | create |
| FILE-W5-15 | `tests/unit/api/test_ownership_access_routes.py` | create |
| FILE-W5-16 | `tests/unit/business_services/test_entitlement_matrix.py` | modify |
| FILE-W5-17 | `tests/verify/verify_ownership.py` | create |
| FILE-W5-18 | `tests/fixtures/j-06-ownership/ownership_flow.json` | create |
| FILE-W5-19 | `tests/fixtures/j-09-commercial-access/access_flow.json` | create |
| FILE-W5-20 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W5-21 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | REQ-13, 14, 29, 30, 32, 33, 35, 37 |
| TEST-W5-I | integration/contract | Postgres (access-request state and entitlement join) | REQ-29, 35 |
| TEST-W5-L | live (smoke) | .venv/bin/python -m tests.verify.verify_ownership (human-run) | CAP-02, CAP-04, J-06, J-09 |

#### Verification Coverage (W5)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-13 / successor required | CAP-04, J-06 | TEST-W5-U | N/A | TEST-W5-L | N/A |  |
| REQ-14 / custodian and admin-completed handover | J-06 | TEST-W5-U | N/A | TEST-W5-L | N/A | needs an exited test identity |
| REQ-29 / admin owner Commercial withheld | CAP-02, J-06, J-09 | TEST-W5-U | TEST-W5-I | TEST-W5-L | N/A |  |
| REQ-30 / reassign ownership | CAP-04, J-06 | TEST-W5-U | N/A | TEST-W5-L | N/A |  |
| REQ-32 / grant and revoke leadership | — | TEST-W5-U | N/A | N/A | N/A | spec evidence: unit |
| REQ-35 / list and decide requests | CAP-02, J-06 | TEST-W5-U | TEST-W5-I | TEST-W5-L | N/A |  |

#### Live-verification intent (W5)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-02, CAP-04, J-06, J-09 |
| Fixture packs | `tests/fixtures/j-06-ownership/ownership_flow.json`, `tests/fixtures/j-09-commercial-access/access_flow.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; Directory test tenant with an exited test identity; Leadership, admin (non-leadership), owner, successor and exited identities with tokens |
| Safe test data | Projects prefixed `SMOKE-`; synthetic Commercial values |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_ownership` |
| Expected observations | Exit 0; PASS for successor, custodian, Commercial withheld then delivered after approval, leadership all-tier read |
| Human look-ats | `Audit table → approval, denial and handover rows` → `Actor, time, event type present for each` |
| Expected evidence | wave-accepted on tip |
| Cleanup | Remove `SMOKE-` projects, requests and leadership grants via the helper teardown |
| Stop conditions | Commercial field delivered to an unapproved admin owner at any point → stop; do not start W6 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --journey J-06` / `--journey J-09` / `--req REQ-29` → none (`verify_access.py` covers CAP-02 tier probes only). New FILE warranted; J-06 extended in W7 |

---

### Phase W6 — Tier-safe search and filters

**GOAL-W6:** Free-text search and filters return only what the viewer's tier allows; counts, facets, snippets and the empty-result breakdown reveal nothing above tier; p95 ≤ 2 s at 10,000 projects and 100 concurrent users (CAP-05, J-02).

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W6-01 | Per-tier generated search columns (tsvector + trigram index) and migration; masked client name excluded below its tier | REQ-16, REQ-23 | — | `src/database/postgres/schema/project_schema.py` modify<br>`tests/unit/database/test_search_columns.py` create | Basic vector contains only Basic-tier text; the real client name of a confidential project is in no vector below its tier; A migration revision is generated by the create script | command / `.venv/bin/pytest tests/unit/database/test_search_columns.py -q` | exit 0; Postgres cases pass | Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | database-migrations.mdc | ADR-002 option A; PM-1 default (Team) is one search column | `feature/INIT-PROJCAT-001-w6-tier-safe-search` |
| TASK-W6-02 | Search repository: per-caller query joining entitlement per row and matching the row's tier vector; filter semantics (OR within, AND across, date-span overlap, unknown dates never match); totals, facets and empty-reason from the entitled set | REQ-15, REQ-16, REQ-23 | TASK-W6-01 | `src/database/postgres/repository/search_repository.py` create<br>`src/models/search_models.py` create<br>`tests/unit/database/test_search_repository.py` create | A term present only in Team or Commercial fields returns no row, count or facet for a Basic-only caller; A masked client name never matches for a Basic-only caller; Date-range, tech-stack-includes and OR/AND cases pass | command / `.venv/bin/pytest tests/unit/database/test_search_repository.py -q` | exit 0; Postgres seeded hidden-only-term cases pass | Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | repository-pattern.mdc | ADR-002 | `feature/INIT-PROJCAT-001-w6-tier-safe-search` |
| TASK-W6-03 | `SearchService` and route: hits go through `TierProjectionService`; no snippet derived from hidden content; empty-result breakdown by filter | REQ-15, REQ-16 | TASK-W6-02 | `src/business_services/search_service.py` create<br>`src/api/v1/search_routes.py` create<br>`tests/unit/business_services/test_search_service.py` create<br>`tests/unit/api/test_search_routes.py` create | Search hits are tier response types; route-coverage test green; Empty result names which filters produced no match using only visible rows | command / `.venv/bin/pytest tests/unit/business_services/test_search_service.py tests/unit/api/test_search_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-001, ADR-002 | `feature/INIT-PROJCAT-001-w6-tier-safe-search` |
| TASK-W6-04 | Live prove of search (J-02) and seeded load check: Basic-only probe for hidden-only term and masked client, filters, p95 ≤ 2 s at 10,000 projects and 100 concurrent users | REQ-15, REQ-16, REQ-23 | TASK-W6-03 | `tests/verify/verify_search.py` create<br>`tests/verify/verify_search_load.py` create<br>`tests/fixtures/cap-05-search/search_cases.json` create<br>`tests/fixtures/j-02-search-journey/journey.json` create<br>`tests/fixtures/cap-05-search/load_seed_spec.json` create | Basic-only identity searching a Team-only or masked-client term gets zero hits, counts and facets; Filter combinations return expected membership; Load check reports p95 ≤ 2 s on the seeded dataset (or records the measured value and raises Q-08) | command / `.venv/bin/python -m tests.verify.verify_search` | exit 0; PASS lines; load result recorded in the wave-acceptance evidence | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_search` | — | — | `feature/INIT-PROJCAT-001-w6-tier-safe-search` |
| TASK-W6-05 | As-built update for W6, including the load-check result | REQ-15 | TASK-W6-04 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify | As-built detail lists W6 behavior and the measured p95; index row overwritten in place | review / PE reviews docs against W6 code on the same PR | docs match shipped behavior | Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-05 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w6-tier-safe-search` |

#### Files (W6)

| ID | Path | Action |
|----|------|--------|
| FILE-W6-01 | `src/database/postgres/schema/project_schema.py` | modify |
| FILE-W6-02 | `tests/unit/database/test_search_columns.py` | create |
| FILE-W6-03 | `src/database/postgres/repository/search_repository.py` | create |
| FILE-W6-04 | `src/models/search_models.py` | create |
| FILE-W6-05 | `tests/unit/database/test_search_repository.py` | create |
| FILE-W6-06 | `src/business_services/search_service.py` | create |
| FILE-W6-07 | `src/api/v1/search_routes.py` | create |
| FILE-W6-08 | `tests/unit/business_services/test_search_service.py` | create |
| FILE-W6-09 | `tests/unit/api/test_search_routes.py` | create |
| FILE-W6-10 | `tests/verify/verify_search.py` | create |
| FILE-W6-11 | `tests/verify/verify_search_load.py` | create |
| FILE-W6-12 | `tests/fixtures/cap-05-search/search_cases.json` | create |
| FILE-W6-13 | `tests/fixtures/j-02-search-journey/journey.json` | create |
| FILE-W6-14 | `tests/fixtures/cap-05-search/load_seed_spec.json` | create |
| FILE-W6-15 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W6-16 | `docs/specification/as-built/implementation-status.md` | modify |

#### Tests (W6)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W6-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) | REQ-15, 16, 23 |
| TEST-W6-I | integration/contract | Postgres (seeded rows with hidden-only terms; counts, facets, empty reason) | REQ-15, 16, 23 |
| TEST-W6-L | live (smoke) | .venv/bin/python -m tests.verify.verify_search (human-run); load via `.venv/bin/python -m tests.verify.verify_search_load` | CAP-05, J-02; NFR performance |

#### Verification Coverage (W6)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-15 / search and filters | CAP-05, J-02 | TEST-W6-U | TEST-W6-I | TEST-W6-L | N/A | rank order not asserted |
| REQ-16 / no hidden match, snippet, count or facet | CAP-05, J-02 | TEST-W6-U | TEST-W6-I | TEST-W6-L | N/A | search is the main leak route |
| REQ-23 / client name masked in search | CAP-07, J-02 | TEST-W6-U | TEST-W6-I | TEST-W6-L | N/A |  |
| NFR p95 ≤ 2 s at 10k projects / 100 users | CAP-05 | N/A | N/A | TEST-W6-L | N/A | load check; unit not applicable |

#### Live-verification intent (W6)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-05, J-02 |
| Fixture packs | `tests/fixtures/cap-05-search/search_cases.json`, `tests/fixtures/j-02-search-journey/journey.json`, `tests/fixtures/cap-05-search/load_seed_spec.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head with search columns; Basic-only, member and admin identities; Seeded dataset of 10,000 synthetic projects loaded by the seed helper |
| Safe test data | Projects prefixed `SMOKE-`; load dataset on a disposable database only |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_search`; Run `.venv/bin/python -m tests.verify.verify_search_load` against the seeded dataset and record p95 |
| Expected observations | Exit 0; PASS for hidden-only term, masked client, filters, empty-reason; load p95 ≤ 2 s or value recorded |
| Human look-ats | `Load-check output → p95 and error rate at 100 concurrent users` → `p95 ≤ 2 s, zero 5xx` |
| Expected evidence | wave-accepted on tip |
| Cleanup | Drop the seeded load dataset and `SMOKE-` rows |
| Stop conditions | Any hit, count or facet derived from hidden content for a Basic-only caller → stop; do not start W7 |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-05` / `--journey J-02` → none (J-02 only touched read probes in W1). New FILE warranted |

---

### Phase W7 — Freshness, overdue tracking, coverage view and CTR-01 close-out

**GOAL-W7:** Review due, stale and overdue flags and the coverage view (kill measures, pending, overdue, exited-owner and exited-member lists) work on an injected UTC clock (CAP-06, J-07, J-08); CTR-01 operations are pinned by a contract test.

| Task | Description | Implements | Depends on | Files (path/action) | Exit criteria | Proof (kind / command\|review) | Expected | Evidence expected | Codebase | Spec path | Verify command | MDC notes | ADR notes | Branch |
|------|-------------|------------|------------|---------------------|---------------|--------------------------------|----------|-------------------|----------|-----------|----------------|-----------|-----------|--------|
| TASK-W7-01 | `Clock` dependency (UTC) via DI; review due date, confirm-current, stale flag, overdue-for-closure flag in the Basic/Team/outside-tier fields per the field model | REQ-17, REQ-18, REQ-19, REQ-20 | — | `src/infra_services/clock_service.py` create<br>`src/business_services/freshness_service.py` create<br>`src/business_services/tier_projection_service.py` modify<br>`src/models/project_models.py` modify<br>`tests/unit/business_services/test_freshness_service.py` create | Due date = confirmation (or creation) date + 90 days, delivered only to owner and admins; Stale flag with last-confirmed date for every viewer past due; overdue flag from the day after planned end, cleared only while planned end is today or later; Boundary-day cases pass with an injected clock | command / `.venv/bin/pytest tests/unit/business_services/test_freshness_service.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-01 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | TDD §9 FF-10: UTC day arithmetic, DI clock; revisit if Ops/PMO needs local day boundary | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |
| TASK-W7-02 | Confirm-current route and flags on read and search output | REQ-18, REQ-19, REQ-20 | TASK-W7-01 | `src/api/v1/review_routes.py` create<br>`tests/unit/api/test_review_routes.py` create | Owner confirm updates last-confirmed, clears stale and recomputes due; non-owner rejected; Stale and overdue indicators appear on record, list and search result for every viewer | command / `.venv/bin/pytest tests/unit/api/test_review_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-02 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |
| TASK-W7-03 | `CoverageService`: measure (a) with start-of-period planned end date, grace period, pending list, back-filled excluded; measure (b); overdue list; exited-owner and exited-active-member lists via batched directory lookup; admin-only route | REQ-21, REQ-34, REQ-20 | TASK-W7-01 | `src/business_services/coverage_service.py` create<br>`src/models/coverage_models.py` create<br>`src/api/v1/coverage_routes.py` create<br>`tests/unit/business_services/test_coverage_service.py` create<br>`tests/unit/api/test_coverage_routes.py` create | Measure (a) uses the planned end date as recorded at period start; in-period reschedules do not remove a project; grace-pending projects are listed and excluded from the denominator; Measure (b) is the % of active records stale at period end; each measure lists the projects behind it; Records whose owner exited and active members who exited are listed until custodian assigned or roll-off; Non-admin access returns 403 and a denial entry | command / `.venv/bin/pytest tests/unit/business_services/test_coverage_service.py tests/unit/api/test_coverage_routes.py -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-03 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | ADR-003 (batched lookup for aggregate views) | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |
| TASK-W7-04 | CTR-01 contract test: registered operations equal the TDD §3.6 set; field-to-tier snapshot guards against tier moves or removals; additive changes allowed | REQ-06, REQ-36 | TASK-W7-02, TASK-W7-03 | `tests/unit/contract/test_ctr01_surface.py` create<br>`tests/unit/contract/ctr01_schema_snapshot.json` create | Test fails when an operation in the set is missing or an undeclared project-returning operation appears; Test fails when a field changes tier or is removed; passes when a field is added | command / `.venv/bin/pytest tests/unit/contract -q` | exit 0 | Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-04 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | CTR-01 compatibility rules; TDD §3.6 | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |
| TASK-W7-05 | Live prove of freshness and coverage (J-07, J-08) and exited-owner listing (J-06 extension) | REQ-18, REQ-19, REQ-20, REQ-21, REQ-34 | TASK-W7-04 | `tests/verify/verify_freshness.py` create<br>`tests/verify/verify_ownership.py` modify<br>`tests/fixtures/cap-06-freshness/freshness_cases.json` create<br>`tests/fixtures/j-07-review/review_flow.json` create<br>`tests/fixtures/j-08-overdue/overdue_flow.json` create | A record seeded past due shows stale to a Basic-only viewer and clears after owner confirm; A seeded past-planned-end active project shows overdue and moving the date to the future clears it; Coverage view for a chosen period returns measures (a) and (b) with project lists; exited-owner project is listed until a custodian is assigned | command / `.venv/bin/python -m tests.verify.verify_freshness` | exit 0; PASS per journey | wave-accepted on tip | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `.venv/bin/python -m tests.verify.verify_freshness` | — | — | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |
| TASK-W7-06 | Close-out docs: as-built final status for the initiative, README operational notes, CTR-01 compatibility note, retention and UTC-clock notes | REQ-21 | TASK-W7-05 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` modify<br>`docs/specification/as-built/implementation-status.md` modify<br>`README.md` modify | As-built detail covers every shipped REQ with its verification; index row overwritten in place; README lists operations and the UTC-clock rule | review / PE reviews docs against shipped code on the same PR | docs match shipped behavior; no deferred REQ shown as live | Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-06 | projcat-api | docs/specification/product/INIT-PROJCAT-001.md | `make check` | — | — | `feature/INIT-PROJCAT-001-w7-freshness-coverage-contract` |

#### Files (W7)

| ID | Path | Action |
|----|------|--------|
| FILE-W7-01 | `src/infra_services/clock_service.py` | create |
| FILE-W7-02 | `src/business_services/freshness_service.py` | create |
| FILE-W7-03 | `src/business_services/tier_projection_service.py` | modify |
| FILE-W7-04 | `src/models/project_models.py` | modify |
| FILE-W7-05 | `tests/unit/business_services/test_freshness_service.py` | create |
| FILE-W7-06 | `src/api/v1/review_routes.py` | create |
| FILE-W7-07 | `tests/unit/api/test_review_routes.py` | create |
| FILE-W7-08 | `src/business_services/coverage_service.py` | create |
| FILE-W7-09 | `src/models/coverage_models.py` | create |
| FILE-W7-10 | `src/api/v1/coverage_routes.py` | create |
| FILE-W7-11 | `tests/unit/business_services/test_coverage_service.py` | create |
| FILE-W7-12 | `tests/unit/api/test_coverage_routes.py` | create |
| FILE-W7-13 | `tests/unit/contract/test_ctr01_surface.py` | create |
| FILE-W7-14 | `tests/unit/contract/ctr01_schema_snapshot.json` | create |
| FILE-W7-15 | `tests/verify/verify_freshness.py` | create |
| FILE-W7-16 | `tests/verify/verify_ownership.py` | modify |
| FILE-W7-17 | `tests/fixtures/cap-06-freshness/freshness_cases.json` | create |
| FILE-W7-18 | `tests/fixtures/j-07-review/review_flow.json` | create |
| FILE-W7-19 | `tests/fixtures/j-08-overdue/overdue_flow.json` | create |
| FILE-W7-20 | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | modify |
| FILE-W7-21 | `docs/specification/as-built/implementation-status.md` | modify |
| FILE-W7-22 | `README.md` | modify |

#### Tests (W7)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W7-U | unit | .venv/bin/pytest tests/unit -q (via `make test`) with injected clock; contract tests | REQ-17–21, 34; CTR-01 |
| TEST-W7-I | integration/contract | Postgres (coverage aggregates); Directory batched lookup via recorded fake | REQ-21, 34 |
| TEST-W7-L | live (smoke) | .venv/bin/python -m tests.verify.verify_freshness (human-run) | CAP-06, J-07, J-08, J-06 (REQ-34) |

#### Verification Coverage (W7)

| REQ / criterion | CAP / J (live rung) | unit | integration/contract | smoke | sandbox | Notes |
|-----------------|---------------------|------|----------------------|-------|---------|-------|
| REQ-17 / review due date | — | TEST-W7-U | N/A | N/A | N/A | spec evidence: unit |
| REQ-18 / owner confirms current | J-07 | TEST-W7-U | N/A | TEST-W7-L | N/A |  |
| REQ-19 / stale flag | CAP-06, J-07 | TEST-W7-U | N/A | TEST-W7-L | N/A |  |
| REQ-20 / overdue-for-closure | CAP-06, J-08 | TEST-W7-U | N/A | TEST-W7-L | N/A |  |
| REQ-21 / kill-criterion measures | CAP-06, J-08 | TEST-W7-U | TEST-W7-I | TEST-W7-L | N/A |  |
| REQ-34 / exited owner and member listed | CAP-06, J-06 | TEST-W7-U | TEST-W7-I | TEST-W7-L | N/A | needs exited test identity |

#### Live-verification intent (W7)

Planning records intent only. Runtime head binding and observed evidence are recorded at human checkpoint `wave-acceptance`.

| Field | Value |
|-------|-------|
| Applicable | yes — new/changed product surface (P15) |
| Environment class | local-compose (API + Postgres + reachable org SSO/directory test tenant) |
| Mode | smoke |
| Prove rungs | CAP-06, J-06, J-07, J-08 |
| Fixture packs | `tests/fixtures/cap-06-freshness/freshness_cases.json`, `tests/fixtures/j-07-review/review_flow.json`, `tests/fixtures/j-08-overdue/overdue_flow.json` (create) |
| Runtime head binding | Bound at `wave-acceptance` against the wave PR head under test (not filled at planning) |
| Prerequisites / dependencies | Postgres up and migrated to head; Directory test tenant with an exited test identity; Owner, admin, Basic-only and exited identities; seed helper can back-date review and planned-end dates |
| Safe test data | Projects prefixed `SMOKE-` with seeded past dates |
| Steps / command | Run `.venv/bin/python -m tests.verify.verify_freshness`; Run `.venv/bin/python -m tests.verify.verify_ownership` to confirm the extended exited-owner probe |
| Expected observations | Exit 0; PASS for stale and overdue flags, confirm clears stale, coverage measures with project lists, exited-owner listing |
| Human look-ats | `Coverage view response → measure (a), measure (b), pending list` → `Counts match the seeded fixtures` |
| Expected evidence | wave-accepted on tip |
| Cleanup | Remove `SMOKE-` projects via the seed helper teardown |
| Stop conditions | Measure counts disagree with seeded fixtures, or an exited owner is not listed → stop; do not close the initiative |
| Overlap check (P15) | `verify_coverage_query.py tests/verify --capability CAP-06` / `--journey J-07\|J-08` → none. `--journey J-06` → `verify_ownership.py` (W5): extended (modify) with the REQ-34 exited-owner probe; new `verify_freshness.py` warranted for CAP-06 |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | Org SSO/directory reachable from a test environment, with a test tenant and one identity per class (Basic-only, member, final-team member, owner, admin, admin-owner, leadership, exited) | TASK-W1-01, every live verify from W1 |
| DEP-02 | Postgres instance for local-compose and for the seeded 10,000-project load run; a human applies migrations with `scripts/run_postgres_migration.sh` | W1 onward (generated revisions) and TASK-W6-04 |
| DEP-03 | Spec revision S-1 (name employee lookup and audit read in CTR-01; fix coverage-view inputs) confirmed by the spec owner/PM before spec merge | TASK-W1-08, TASK-W4-01 |
| DEP-04 | PE confirmation of the P13 waiver (see §7) on the PR | spec-lgtm |
| DEP-05 | `develop` vs `main` PR base confirmed at forge time (FF-12 / AF-2) | spec PR publish |
| DEP-06 | Wave order W0 → W7 (each wave depends on the previous wave's merge) | all |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Directory/SSO may not meet A-1/A-9 (per-request freshness, batch lookup, static-key JWT) — TDD D-1 | TASK-W1-01 runs first and records evidence; fallbacks are fixed in TDD §9 (batched singles; token adapter in `infra_services/`); fail closed meanwhile (Q-02). If per-request lookup cannot meet latency, ADR-003 revisit trigger fires and a superseding ADR is needed |
| RISK-02 | Tier leakage through any read surface (highest-impact failure) | ADR-001 single projection, import-linter contracts, route-coverage test as merge gate (TASK-W1-06); search handled through the same projection (W6); Basic-only live probe per surface; stop condition in every live block |
| RISK-03 | CTR-01 entry point in the spec does not yet name employee lookup and audit read (S-1); projcat-web may specify against an incomplete contract | DEP-03; TASK-W7-04 pins the operation set; both operations derive from existing REQs (REQ-10/13/14/30, REQ-37) so this plan does not widen product scope, but the spec edit needs spec-owner/PM confirmation |
| RISK-04 | ADR lint-evidence digests cannot be reproduced at plan time (§7 P13) | P13 waived by requester instruction; content lint passes and ADRs are unchanged since acceptance. PE may reject the waiver on the PR, in which case the ADR owner re-records the rows and the plan is re-run |
| RISK-05 | Live verification needs real SSO identities including an exited one, and a 10k-row seed (FF-09) | DEP-01/02; `tests/README.md` (TASK-W0-05) documents identity classes; tier-leak guard is unit-level and CI-gating, live probes are the second layer (TDD §5) |
| RISK-06 | Greenfield: `make check` and `make test` do not exist until TASK-W0-01 | W0 opens the plan (FF-08); W0 proofs after TASK-W0-01 use the real commands |
| RISK-07 | MDC `testing-verify-flows.mdc` treats `tests/unit/` as a deferred target while spec/TDD §5 name `tests/unit` | Plan follows spec/TDD; `pyproject` sets `testpaths = ["tests"]` with the standard excludes, so unit tests under `tests/unit/` are collected |
| RISK-08 | Audit shares capacity and backup scope with business data (ADR-004 consequence); denial-log write failures are logged, not fatal | Accepted in TDD §9 FF-04b; ADR-004 revisit triggers |
| RISK-09 | PM-1: tier of the real client name of a masked project is not decided | Default Team and above; change is one projection row (ADR-001) and one search column (ADR-002); touches TASK-W1-06, TASK-W3-06, TASK-W6-01 |
| RISK-10 | Date semantics (UTC day, injected clock) not stated in spec (FF-10, S-2) | Default UTC; `Clock` via DI (TASK-W7-01); PM revisit only if Ops/PMO needs local boundaries |
| RISK-11 | Q-08 p95 ≤ 2 s may be missed at 10k rows / 100 users | Measured in TASK-W6-04; if missed, record the value, raise Q-08 with PM, tune indexes before any engine change (ADR-002 revisit trigger) |
| RISK-12 | Wave PRs are large (W3, W5 touch many files) | Tasks keep one responsibility each and a same-wave DAG; PE may split a wave before spec merge by revising this plan |

---

## 5. Out of scope

- All screens, indicators and session handling — projcat-web.
- SSO/directory administration, SSO group membership, employee exit processing — external.
- Outbound notifications and reminders; bulk import; resourcing/CRM/finance sync; document hosting; joiner checklists; reopening closed projects; per-field permission matrix; coverage-of-real-projects measurement.
- Any admin UI for the audit log (PM-2 default: API operation only).
- Any REQ or CTR-01 behavior not in the spec revision on this branch.

---

## 6. As-built and docs tasks

> Update these in the **same PR** as the code they describe. Each wave ends with an as-built task (TASK-W0-07, TASK-W1-10, TASK-W2-05, TASK-W3-08, TASK-W4-06, TASK-W5-07, TASK-W6-05, TASK-W7-06).

| Task | File | Action |
|------|------|--------|
| Create/update per-initiative as-built detail | `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md` | Created in W0, modified in each later wave — one file per initiative, never appended across initiatives |
| Update as-built index row | `docs/specification/as-built/implementation-status.md` | Overwrite this initiative's one row in place (status + pointer); add the `## Testing harness` section in W0 — never append a new table |
| Live-verify coverage marker | each `tests/verify/verify_*.py` | First ~20 lines carry `prayog:covers: CAP-…, J-…, REQ-…` matching the wave's `verification.live.covers` (extended files gain ids). **Do not** edit `tests/README.md` for this |

> **ADR lifecycle** — ADR files were accepted before planning. This plan adds no ADR promotion tasks.

---

## 7. Plan check summary

Before P1: sources CURRENT, commands RESOLVED (see table above).

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | All 38 REQ ids in §1; every wave cites its REQs via TASK Implements |
| P2 | PASS | Every REQ has ≥1 TASK (checked programmatically); every TASK implements ≥1 REQ; no `REQ-W*` ids |
| P3 | PASS | Every TASK lists FILE paths; no docs-only task omits files |
| P4 | PASS | Every TASK has observable exit criteria, proof (command or review), expected result and evidence location; identical fields are in §9 `exit` |
| P5 | PASS | Each wave has unit rows; integration rows name one boundary (Postgres or Directory); live rows are human-run under `tests/verify`; Verification Coverage maps each criterion. W0 has no integration boundary and states so |
| P6 | PASS | No scope beyond the spec. Employee lookup and audit read are the two CTR-01 operations added by TDD §3.6 and inferred from REQ-10/13/14/30 and REQ-37; flagged as S-1 (RISK-03) |
| P7 | PASS | Feasibility items FF-08…FF-11 and TDD D-1/FF-10 are scheduled (W0, W1-01, W7-01, TDD §5) with defaults; residual operational risks in §4 |
| P8 | PASS | Linear wave order and same-wave task DAGs documented |
| P9 | PASS | Per-wave as-built task updates `Implementation-Status-INIT-PROJCAT-001.md` and the index row; `tests/README.md` is not used for coverage |
| P10 | PASS | Self-contained per wave; digests and commands populated; live prerequisites, safe data, cleanup and stop conditions stated |
| P11 | PASS | MDC notes recorded on tasks (architecture, repository-pattern, infra-services, http-api-conventions, database-migrations, fail-fast, logging, pydantic, testing-verify-flows, python-tooling); RISK-07 records the one tension |
| P12 | PASS | All five required ADR files exist in `docs/specification/adr/` with `Status: Accepted` and are cited on the TASKs they bind (ADR-001: W1-06/07, W3-06…; ADR-002: W6; ADR-003: W1-02, W4-01, W5-01, W7-03; ADR-004: W1-04 and every audited write; ADR-005: W3-02/03/05) |
| P13 | **WAIVED** | §0 present, TDD `Accepted`, PE sign-off complete, all five ADRs `Accepted` with both boundary fields `false`. `adr_boundary_lint.py --require-sources` with sources rebuilt from the spec REQ rows and the feasibility `FF-*` text: PASS 5/5. **`--verify-lint-evidence` FAIL 5/5:** each recorded digest differs from the recomputed one. The digest hashes the source files under their absolute paths, which the ADRs do not record, so this check cannot reproduce what was recorded at acceptance. The ADR files are unchanged since the acceptance commit `0bb4f2e` (git shows no later edit), so the cause is source parity, not a content change. Per the skill a mismatch is a FAIL regardless of cause. **Waiver:** the requester instructed in-session on 2026-12-17 to waive P13 and re-run; basis = content lint PASS 5/5 plus ADR files unchanged since acceptance commit `0bb4f2e`. The accepted ADRs were not edited. This waiver is a requester instruction, not a PE approval artifact — PE confirms or rejects it when reviewing the PR (§8 checklist) |
| P14 | PASS | §9 present; wave ids W0…W7 match; every TASK has codebase, spec_path, verify_command (wave level), Implements; each wave has `tasks[]` and a body task table |
| P15 | PASS | Every wave adds product surface and co-ships ≥1 unit TEST, ≥1 `tests/verify` FILE and fixture pack(s) with `covers` including `CAP-*`/`J-*`. Overlap checks recorded per wave (`tests/verify` is absent, so `verify_coverage_query.py` has nothing to match at planning; extensions of `verify_access.py` in W1 and `verify_ownership.py` in W7 are `modify`). Capability and journey rungs are listed separately in `covers` |
| P16 | PASS | `workmanifest_contract.py` on §9: `python prayog-skills/scripts/workmanifest_contract.py` on this file: "WorkManifest contract passed." (exit 0) |

Cross-artifact consistency pass (read-only): spec REQ ids ↔ §1 ↔ TASK Implements (38/38, no extras); §2 tasks ↔ §9 `tasks[]` (generated from one source, ids and files identical); ADR citations point at existing Accepted files; PRD/map/scope/G1 citations equal the spec header. No corrections were needed in other artifacts. Items owned by other artifacts and not changed here: S-1 and S-2 (spec), AF-1 (stale "Spec PR: pending" text in the spec header).

---

## 8. Forge / PR instructions

> Persist this plan locally and publish via `/commit-workspace` to the **Draft spec PR** branch alongside spec, feasibility and TDD. Nothing was committed, pushed, labelled or opened by this run. Label remains **`spec-pending`**.

```
Branch:   chore/INIT-PROJCAT-001-spec-projcat-api  (Draft PR #2)
PR title: "[INIT-PROJCAT-001] Spec — projcat-api"
PR body:  link meta PRD PR; paste §1 Requirements table + wave goals summary

Required reviewers: tarento-sdd-poc-0538/pe-team
Review deadline: 2026-12-22

PE checklist (before spec-lgtm):
  [ ] Spec + feasibility + TDD + Accepted ADRs + this plan on current head
  [ ] §0 PE sign-off on TDD marked complete
  [ ] P13 waiver (see §7) confirmed by PE
  [ ] S-1 spec edit made (CTR-01 names employee lookup and audit read)
  [ ] Wave order and dependencies make sense
  [ ] Done-when / exit criteria are observable and testable (P4)
  [ ] Verification Coverage maps every criterion to a layer (P5)
  [ ] WorkManifest YAML (§9) passes workmanifest-contract-pass (P16)
  [ ] P1–P16 all pass (including P15 co-ship)

After spec-lgtm + Approve + merge — /create-board-tickets from §9 (post-merge only).
Then Pass-1: /pre-implement → /loop-spec → wave-acceptance (human runs the co-shipped script)
Then Pass-2: /learning-extract → /ground-spec → wave-signoff (merge only)
```

---

## 10. Coding-readiness unlock (PE — after plan on head)

| Item | Value |
|------|-------|
| Workflow outcome | `pass` — P1–P12, P14–P16 PASS; P13 waived (requester instruction 2026-12-17; digest not reproducible, content lint PASS, ADR files unchanged since `0bb4f2e`) |
| Verdict | GATE OPEN REQUEST (pending PE confirmation of the P13 waiver) |
| Spec PR | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 |
| Spec PR head SHA | `0bb4f2efd2efa81c673b5c3233d3aa561ba3b130` (plan not yet on head) |
| Gate label (current) | `spec-pending` |
| Gate label (target) | `spec-lgtm` — after the plan is published on the PR head |
| Local plan path | `docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md` |
| Forge readiness | `handoff.forge` filled below for `/commit-workspace` — nothing committed by this skill |
| Blocking items | none for coding-readiness. Before merge: S-1 spec edit (DEP-03); PE confirmation of the P13 waiver |

If PE rejects the P13 waiver, the ADR owner re-records each `Lint evidence` row from a reproducible invocation and `/spec-implementation-plan` is re-run.

Provision labels when missing:

```bash
launchpad apply-gates --repo <name> --apply
```

PE actions (all on **exact current head**):

1. Remove `spec-pending`, `spec-blocked`, `spec-revised`, `spec-stale`; add **`spec-lgtm`**
2. Submit GitHub **Approve** with the attestation body below
3. Mark the Draft PR **Ready for review**
4. Authorize merge (human or policy); then **`/create-board-tickets`** from §9

### Approve attestation body

```text
Spec package approved
initiative: INIT-PROJCAT-001
spec_pr_head_sha: <exact head at approval>
meta_pr_head_sha: a614c99907068c4ec2c8df6735ebf67ee99fbbc7
impact_map_revision: 3
prd_digest: sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789
scope_digest: sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2
plan_digest: sha256:<computed by PE tooling on the final head>
artifacts:
  - docs/specification/product/INIT-PROJCAT-001.md
  - docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md
  - docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md
  - docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md
```

Never infer approval from `spec-lgtm` alone — Approve, label and artifact digests must match the same head SHA.

| PE action | Remove | Add |
|-----------|--------|-----|
| Pending/new revision | `spec-lgtm`, `spec-blocked` | `spec-pending` |
| Request changes/hold | `spec-pending`, `spec-lgtm` | `spec-blocked` |
| Approve full package | `spec-pending`, `spec-blocked`, `spec-revised`, `spec-stale` | `spec-lgtm` |

---

## 9. WorkManifest seed

> `/create-board-tickets` creates one GitHub Issue per wave (`W0`…`W7`) from this section **after spec merge**. Wave ids are exactly `W{n}`; each TASK implements product `REQ-*` ids. Contract: `prayog-skills/references/workmanifest-contract.md` (`prayog/v1`). `target.org` and `target.project` come from `projcat-meta/config/governance-tarento-sdd-poc-0538.yaml` → `project_board.name`. No board status, observed evidence or runtime head appears here.

```yaml
# Generated by /spec-implementation-plan — 2026-12-17
# LOCAL — do not commit to prayog-skills upstream
apiVersion: prayog/v1
kind: WorkManifest
initiative: INIT-PROJCAT-001
metadata:
  title: INIT-PROJCAT-001 — projcat-api Project Catalogue
  summary: |
    Greenfield FastAPI service that is the system of record for the Project Catalogue and the only enforcer of visibility tiers and confidential masking. Eight linear waves: scaffold, tiering and audit, value lists, records, team/closure, ownership/Commercial access, search, freshness/coverage.
  playbook:
  - docs/specification/product/INIT-PROJCAT-001.md
  - docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md
target:
  org: tarento-sdd-poc-0538
  project: tarento-sdd-poc-0538 Board
defaults:
  initiative: INIT-PROJCAT-001
  parent: EPIC
  labels:
  - INIT-PROJCAT-001
epic:
  id: EPIC
  repo: projcat-api
  title: '[feature] INIT-PROJCAT-001 — Project Catalogue register (projcat-api)'
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: N/A — epic is a board container; each wave carries its own live verify_command
  body: |
    ## Objective

    Deliver the Project Catalogue system of record (projcat-api): project records and lifecycle, tiered visibility and confidential masking, handovers and ownership, tier-safe search, freshness and coverage measures, value lists, leadership and Commercial-access approvals, audit and denial logging. Provider of CTR-01.

    ## Waves

    | Wave | Goal |
    |------|------|
    | W0 | Scaffold, toolchain and authenticated edge |
    | W1 | Identity, entitlement, tier projection and audit foundation |
    | W2 | Maintained value lists and value requests |
    | W3 | Project records: create, edit, back-fill, planned end date, links, masking, conflicts |
    | W4 | Team membership, closure handover and final team |
    | W5 | Ownership, custodians, leadership and Commercial-access approval |
    | W6 | Tier-safe search and filters |
    | W7 | Freshness, overdue tracking, coverage view and CTR-01 close-out |

    ## References

    - Spec: docs/specification/product/INIT-PROJCAT-001.md
    - Implementation plan: docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md
    - Technical review: docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md
work:
- id: W0
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W0] Scaffold, toolchain and authenticated edge'
  depends_on: []
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_access
  tasks:
  - id: TASK-W0-01
    implements:
    - REQ-08
    depends_on: []
    files:
    - path: pyproject.toml
      action: create
    - path: Makefile
      action: create
    - path: pyrightconfig.json
      action: create
    - path: .importlinter
      action: create
    - path: .pre-commit-config.yaml
      action: create
    - path: scripts/setup_dev.sh
      action: create
    - path: .gitignore
      action: modify
    exit:
      criteria:
      - '`make check` runs format, lint, types and layers targets and exits 0 on the skeleton'
      - '`make test` collects `tests/` excluding `tests/debug`, `tests/verify`, `tests/e2e`'
      - '`tests/config.yaml` is gitignored'
      proof:
        kind: command
        command: make check && make test
        expected: exit 0 for both; import-linter reports the layer contract KEPT
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-01
  - id: TASK-W0-02
    implements:
    - REQ-08
    depends_on:
    - TASK-W0-01
    files:
    - path: src/main.py
      action: create
    - path: src/app.py
      action: create
    - path: src/configs/app_settings.py
      action: create
    - path: src/logging/setup_logging.py
      action: create
    - path: src/di/container.py
      action: create
    - path: src/exceptions/base_exceptions.py
      action: create
    - path: src/api/health_routes.py
      action: create
    - path: tests/unit/test_app_startup.py
      action: create
    exit:
      criteria:
      - '`create_app()` returns an app; `GET /health` returns 200 with an `ok` body'
      - A raised `BaseAppException` subclass renders the standard error envelope with a stable code
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/test_app_startup.py -q
        expected: exit 0; health and error-envelope tests pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-02
  - id: TASK-W0-03
    implements:
    - REQ-08
    depends_on:
    - TASK-W0-02
    files:
    - path: src/common/auth/auth_middleware.py
      action: create
    - path: src/models/auth_models.py
      action: create
    - path: tests/unit/auth/test_auth_middleware.py
      action: create
    - path: src/app.py
      action: modify
    exit:
      criteria:
      - Request without a token returns 401 envelope with no body data
      - Request with a bad signature or expired token returns 401
      - '`AuthContext` exposes `user_id`; `tenant_id` and `role` are optional and no code path reads them'
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/auth/test_auth_middleware.py -q
        expected: exit 0; 401 cases and user_id-only assertions pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-03
  - id: TASK-W0-04
    implements:
    - REQ-37
    depends_on:
    - TASK-W0-01
    files:
    - path: src/infra_services/postgres_service.py
      action: create
    - path: src/database/postgres/schema/base.py
      action: create
    - path: postgres_migrations/env.py
      action: create
    - path: alembic.ini
      action: create
    - path: scripts/create_postgres_migration.sh
      action: create
    - path: scripts/run_postgres_migration.sh
      action: create
    - path: tests/unit/infra/test_postgres_service.py
      action: create
    exit:
      criteria:
      - Session factory opens and closes via the lifespan hook; a failed connection raises a typed error
      - '`scripts/create_postgres_migration.sh` is executable and invokes Alembic `revision --autogenerate`'
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/infra/test_postgres_service.py -q && make check
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-04
  - id: TASK-W0-05
    implements:
    - REQ-08
    depends_on:
    - TASK-W0-02
    files:
    - path: .github/workflows/ci.yml
      action: modify
    - path: tests/README.md
      action: create
    - path: tests/config.yaml.example
      action: create
    - path: tests/_helpers/config.py
      action: create
    - path: tests/_helpers/http_client.py
      action: create
    - path: tests/_helpers/tokens.py
      action: create
    - path: tests/_helpers/api_paths.py
      action: create
    exit:
      criteria:
      - CI job named `ci` runs `make check` and `make test` and no longer echoes a placeholder
      - '`tests/README.md` states setup, check, test, the live verify command and the identity classes live runs need'
      proof:
        kind: review
        review: PE reviews `.github/workflows/ci.yml` and `tests/README.md` against testing-verify-flows.mdc and python-tooling.mdc
        expected: workflow runs the two make targets; README commands match the Makefile and verify module names
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-05
  - id: TASK-W0-06
    implements:
    - REQ-08
    depends_on:
    - TASK-W0-03
    - TASK-W0-05
    files:
    - path: tests/verify/verify_access.py
      action: create
    - path: tests/fixtures/cap-02-access/identities.example.json
      action: create
    exit:
      criteria:
      - '`verify_access` prints PASS for: no token → 401, tampered token → 401'
      - No response body of a denied call contains project fields
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_access
        expected: exit 0; PASS lines for the unauthenticated and tampered-token probes
        evidence_expected: wave-accepted on tip
  - id: TASK-W0-07
    implements:
    - REQ-08
    depends_on:
    - TASK-W0-06
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: create
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    - path: README.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W0 capabilities, verification and deferrals; the index row points to it
      - README states setup, check, test, run, and the §3.7 deviation
      proof:
        kind: review
        review: PE reviews the three docs against the W0 code on the same PR
        expected: docs match shipped behavior; no row claims unbuilt behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-07
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_access
      covers:
      - CAP-02
      - REQ-08
      dependencies:
      - API process up locally
      fixtures:
      - tests/fixtures/cap-02-access/identities.example.json
      prerequisites:
      - '`make setup` done; app running locally with the test verification key configured'
      - '`tests/config.yaml` copied from the example'
      safe_test_data:
      - Synthetic tokens only; no directory or database data is read
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_access`
      expected_observations:
      - Script exits 0 and prints PASS for the no-token and tampered-token probes
      evidence_expected: wave-accepted on tip
      cleanup:
      - None — W0 writes no data
      stop_conditions:
      - Non-zero exit or any 2xx on an unauthenticated call → stop; do not start W1
  body: |
    ## Wave goal

    A runnable, CI-gated FastAPI skeleton (toolchain, layering contracts, migrations scripts, DI, logging, error envelope) whose every route sits behind token verification; unauthenticated calls are denied with no data. Closes FF-08 (scaffold wave first).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W0-01 | REQ-08 | — | `make check` runs format, lint, types and layers targets and exits 0 on the skeleton; `make test` collects `tests/` excluding `tests/debug`, `tests/verify`, `tests/e2e`; `tests/config.yaml` is gitignored | command/make check && make test |
    | TASK-W0-02 | REQ-08 | TASK-W0-01 | `create_app()` returns an app; `GET /health` returns 200 with an `ok` body; A raised `BaseAppException` subclass renders the standard error envelope with a stable code | command/.venv/bin/pytest tests/unit/test_app_startup.py -q |
    | TASK-W0-03 | REQ-08 | TASK-W0-02 | Request without a token returns 401 envelope with no body data; Request with a bad signature or expired token returns 401; `AuthContext` exposes `user_id`; `tenant_id` and `role` are optional and no code path reads them | command/.venv/bin/pytest tests/unit/auth/test_auth_middleware.py -q |
    | TASK-W0-04 | REQ-37 | TASK-W0-01 | Session factory opens and closes via the lifespan hook; a failed connection raises a typed error; `scripts/create_postgres_migration.sh` is executable and invokes Alembic `revision --autogenerate` | command/.venv/bin/pytest tests/unit/infra/test_postgres_service.py -q && make check |
    | TASK-W0-05 | REQ-08 | TASK-W0-02 | CI job named `ci` runs `make check` and `make test` and no longer echoes a placeholder; `tests/README.md` states setup, check, test, the live verify command and the identity classes live runs need | review/PE reviews `.github/workflows/ci.yml` and `tests/README.md` against testing-verify-flows.mdc and python-tooling.mdc |
    | TASK-W0-06 | REQ-08 | TASK-W0-03, TASK-W0-05 | `verify_access` prints PASS for: no token → 401, tampered token → 401; No response body of a denied call contains project fields | command/.venv/bin/python -m tests.verify.verify_access |
    | TASK-W0-07 | REQ-08 | TASK-W0-06 | As-built detail lists W0 capabilities, verification and deferrals; the index row points to it; README states setup, check, test, run, and the §3.7 deviation | review/PE reviews the three docs against the W0 code on the same PR |

    ## Done when

    - [ ] All W0 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_access` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W1
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W1] Identity, entitlement, tier projection and audit foundation'
  depends_on:
  - W0
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_access
  tasks:
  - id: TASK-W1-01
    implements:
    - REQ-08
    - REQ-33
    depends_on: []
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: tests/config.yaml.example
      action: modify
    - path: tests/_helpers/tokens.py
      action: modify
    exit:
      criteria:
      - Written D-1 record states token format (static-key JWT or not), per-request lookup feasibility, batch-lookup availability, and the named exited test identity
      - If a premise failed, the record names the TDD §9 fallback adopted (batched singles and/or token adapter in `infra_services/`)
      proof:
        kind: review
        review: PE reviews the D-1 section of the as-built detail before TASK-W1-02 starts
        expected: each of the four questions answered with evidence; fallback chosen where needed
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-01
  - id: TASK-W1-02
    implements:
    - REQ-07
    - REQ-08
    - REQ-33
    depends_on:
    - TASK-W1-01
    files:
    - path: src/infra_services/directory_client_service.py
      action: create
    - path: src/models/directory_models.py
      action: create
    - path: src/exceptions/directory_exceptions.py
      action: create
    - path: tests/unit/infra/test_directory_client_service.py
      action: create
    - path: tests/unit/infra/test_directory_contract.py
      action: create
    exit:
      criteria:
      - Unreachable or malformed directory response raises `DirectoryUnavailableError` and logs ERROR without payload
      - A second lookup of the same user inside one request does not call the directory again; a new request does
      - The same contract tests pass against the recorded fake; the real-directory run is recorded in the evidence file
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/infra -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-02
  - id: TASK-W1-03
    implements:
    - REQ-06
    - REQ-36
    depends_on: []
    files:
    - path: src/database/postgres/schema/project_schema.py
      action: create
    - path: src/database/postgres/schema/membership_schema.py
      action: create
    - path: src/database/postgres/repository/project_repository.py
      action: create
    - path: src/database/postgres/repository/membership_repository.py
      action: create
    - path: src/models/project_models.py
      action: create
    - path: postgres_migrations/env.py
      action: modify
    - path: tests/unit/database/test_project_repository.py
      action: create
    exit:
      criteria:
      - Repositories return full-detail Pydantic models, never ORM objects
      - A migration revision exists under `postgres_migrations/versions/` produced by `scripts/create_postgres_migration.sh` (path recorded in the evidence file)
      - Repository integration test creates and reads a project against Postgres
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_project_repository.py -q
        expected: exit 0; Postgres integration cases pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-03
  - id: TASK-W1-04
    implements:
    - REQ-37
    - REQ-38
    depends_on:
    - TASK-W1-03
    files:
    - path: src/database/postgres/schema/audit_schema.py
      action: create
    - path: src/database/postgres/repository/audit_repository.py
      action: create
    - path: src/database/postgres/repository/denial_repository.py
      action: create
    - path: src/models/audit_models.py
      action: create
    - path: src/exceptions/audit_exceptions.py
      action: create
    - path: tests/unit/database/test_audit_denial_repositories.py
      action: create
    exit:
      criteria:
      - Audit append failure raises `AuditWriteError` and the business transaction rolls back (fake session test)
      - 'Postgres privilege test: UPDATE and DELETE on the audit table are rejected for the application role'
      - A failed denial write logs ERROR and leaves the response unchanged
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_audit_denial_repositories.py -q
        expected: exit 0; privilege and rollback cases pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-04
  - id: TASK-W1-05
    implements:
    - REQ-06
    - REQ-07
    - REQ-08
    - REQ-33
    depends_on:
    - TASK-W1-02
    - TASK-W1-03
    files:
    - path: src/business_services/entitlement_service.py
      action: create
    - path: src/models/entitlement_models.py
      action: create
    - path: tests/unit/business_services/test_entitlement_matrix.py
      action: create
    exit:
      criteria:
      - Every viewer × project cell of the spec access matrix resolves to the expected tier
      - Exited or unknown caller never reaches `tier_for`
      - Membership change is reflected on the next call (no cross-request memo)
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q
        expected: exit 0; one case per matrix row
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-05
  - id: TASK-W1-06
    implements:
    - REQ-06
    - REQ-23
    - REQ-33
    depends_on:
    - TASK-W1-03
    files:
    - path: src/business_services/tier_projection_service.py
      action: create
    - path: src/models/project_models.py
      action: modify
    - path: .importlinter
      action: modify
    - path: tests/unit/business_services/test_tier_projection.py
      action: create
    - path: tests/unit/api/test_route_projection_coverage.py
      action: create
    exit:
      criteria:
      - Each tier type has exactly its field set; higher-tier fields are absent, not null
      - Route-coverage test fails when a project-returning route bypasses the projection
      - A test fails if any route grants or removes admin rights
      - '`make layers` fails if `src.api` imports a full-detail model'
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_tier_projection.py tests/unit/api/test_route_projection_coverage.py -q && make check
        expected: exit 0; field-set equality and route enumeration green
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-06
  - id: TASK-W1-07
    implements:
    - REQ-06
    - REQ-07
    - REQ-08
    - REQ-38
    depends_on:
    - TASK-W1-04
    - TASK-W1-05
    - TASK-W1-06
    files:
    - path: src/api/v1/project_read_routes.py
      action: create
    - path: src/business_services/project_read_service.py
      action: create
    - path: src/api/v1/__init__.py
      action: modify
    - path: tests/unit/api/test_project_read_routes.py
      action: create
    exit:
      criteria:
      - A Basic-only caller reading a project receives Basic fields only and one denial entry exists with caller, project, requested tier, time
      - Exited caller receives 401 and a denial entry
      - Directory failure returns denial and logs ERROR; no project data
      - Response `ETag` carries the project version
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api/test_project_read_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-07
  - id: TASK-W1-08
    implements:
    - REQ-37
    depends_on:
    - TASK-W1-04
    - TASK-W1-05
    files:
    - path: src/api/v1/audit_routes.py
      action: create
    - path: src/business_services/audit_read_service.py
      action: create
    - path: tests/unit/api/test_audit_routes.py
      action: create
    exit:
      criteria:
      - Admin receives entries filtered by project, event type, actor and time range with paging; non-admin receives 403 and a denial entry
      - No route allows editing or deleting an audit entry
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api/test_audit_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-08
  - id: TASK-W1-09
    implements:
    - REQ-06
    - REQ-07
    - REQ-08
    - REQ-37
    depends_on:
    - TASK-W1-07
    - TASK-W1-08
    files:
    - path: tests/verify/verify_access.py
      action: modify
    - path: tests/fixtures/cap-02-access/seed_projects.json
      action: create
    - path: tests/_helpers/seed.py
      action: create
    exit:
      criteria:
      - Basic-only identity reading a seeded project receives no Team or Commercial field on record and list
      - A member is delivered Team on the member project and Basic on another, and a membership change shows on the next request
      - Exited test identity is denied on every probe
      - An audit entry is readable by an admin identity for a seeded audited change
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_access
        expected: exit 0; PASS lines for each probe
        evidence_expected: wave-accepted on tip
  - id: TASK-W1-10
    implements:
    - REQ-06
    depends_on:
    - TASK-W1-09
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W1 behavior and the D-1 outcome; the index row is overwritten in place, no new table
      proof:
        kind: review
        review: PE reviews docs against W1 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W1.md § TASK-W1-10
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_access
      covers:
      - CAP-02
      - REQ-06
      - REQ-07
      - REQ-08
      - REQ-37
      dependencies:
      - Postgres up and migrated to head
      - Org SSO/directory test tenant reachable
      fixtures:
      - tests/fixtures/cap-02-access/seed_projects.json
      - tests/fixtures/cap-02-access/identities.example.json
      prerequisites:
      - Test identities per tier class exist (Basic-only, member, admin, exited) and tokens obtainable per D-1
      - Migrations applied by a human via `scripts/run_postgres_migration.sh head`
      safe_test_data:
      - Seeded synthetic projects prefixed `SMOKE-`; synthetic members only
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_access` against the local stack
      expected_observations:
      - Exit 0; PASS for Basic-only record, list, member vs non-member, exited identity, admin audit read
      human_observations:
      - locus: Audit table → rows for the seeded audited change
        expect: Entries carry actor, time, event type, project
        covers:
        - CAP-02
      evidence_expected: wave-accepted on tip
      cleanup:
      - Remove `SMOKE-` projects and memberships via the seed helper teardown
      stop_conditions:
      - Any Team or Commercial field in a Basic-only response → stop immediately; do not continue to W2
  body: |
    ## Wave goal

    Every read surface returns exactly the caller's tier (ADR-001), computed per request from directory state and project data (ADR-003), with audit entries committing in the business transaction (ADR-004) and denials logged. Verifies directory assumptions A-1/A-9 first (D-1).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W1-01 | REQ-08, REQ-33 | — | Written D-1 record states token format (static-key JWT or not), per-request lookup feasibility, batch-lookup availability, and the named exited test identity; If a premise failed, the record names the TDD §9 fallback adopted (batched singles and/or token adapter in `infra_services/`) | review/PE reviews the D-1 section of the as-built detail before TASK-W1-02 starts |
    | TASK-W1-02 | REQ-07, REQ-08, REQ-33 | TASK-W1-01 | Unreachable or malformed directory response raises `DirectoryUnavailableError` and logs ERROR without payload; A second lookup of the same user inside one request does not call the directory again; a new request does; The same contract tests pass against the recorded fake; the real-directory run is recorded in the evidence file | command/.venv/bin/pytest tests/unit/infra -q |
    | TASK-W1-03 | REQ-06, REQ-36 | — | Repositories return full-detail Pydantic models, never ORM objects; A migration revision exists under `postgres_migrations/versions/` produced by `scripts/create_postgres_migration.sh` (path recorded in the evidence file); Repository integration test creates and reads a project against Postgres | command/.venv/bin/pytest tests/unit/database/test_project_repository.py -q |
    | TASK-W1-04 | REQ-37, REQ-38 | TASK-W1-03 | Audit append failure raises `AuditWriteError` and the business transaction rolls back (fake session test); Postgres privilege test: UPDATE and DELETE on the audit table are rejected for the application role; A failed denial write logs ERROR and leaves the response unchanged | command/.venv/bin/pytest tests/unit/database/test_audit_denial_repositories.py -q |
    | TASK-W1-05 | REQ-06, REQ-07, REQ-08, REQ-33 | TASK-W1-02, TASK-W1-03 | Every viewer × project cell of the spec access matrix resolves to the expected tier; Exited or unknown caller never reaches `tier_for`; Membership change is reflected on the next call (no cross-request memo) | command/.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q |
    | TASK-W1-06 | REQ-06, REQ-23, REQ-33 | TASK-W1-03 | Each tier type has exactly its field set; higher-tier fields are absent, not null; Route-coverage test fails when a project-returning route bypasses the projection; A test fails if any route grants or removes admin rights; `make layers` fails if `src.api` imports a full-detail model | command/.venv/bin/pytest tests/unit/business_services/test_tier_projection.py tests/unit/api/test_route_projection_coverage.py -q && make check |
    | TASK-W1-07 | REQ-06, REQ-07, REQ-08, REQ-38 | TASK-W1-04, TASK-W1-05, TASK-W1-06 | A Basic-only caller reading a project receives Basic fields only and one denial entry exists with caller, project, requested tier, time; Exited caller receives 401 and a denial entry; Directory failure returns denial and logs ERROR; no project data; Response `ETag` carries the project version | command/.venv/bin/pytest tests/unit/api/test_project_read_routes.py -q |
    | TASK-W1-08 | REQ-37 | TASK-W1-04, TASK-W1-05 | Admin receives entries filtered by project, event type, actor and time range with paging; non-admin receives 403 and a denial entry; No route allows editing or deleting an audit entry | command/.venv/bin/pytest tests/unit/api/test_audit_routes.py -q |
    | TASK-W1-09 | REQ-06, REQ-07, REQ-08, REQ-37 | TASK-W1-07, TASK-W1-08 | Basic-only identity reading a seeded project receives no Team or Commercial field on record and list; A member is delivered Team on the member project and Basic on another, and a membership change shows on the next request; Exited test identity is denied on every probe; An audit entry is readable by an admin identity for a seeded audited change | command/.venv/bin/python -m tests.verify.verify_access |
    | TASK-W1-10 | REQ-06 | TASK-W1-09 | As-built detail lists W1 behavior and the D-1 outcome; the index row is overwritten in place, no new table | review/PE reviews docs against W1 code on the same PR |

    ## Done when

    - [ ] All W1 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_access` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W2
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W2] Maintained value lists and value requests'
  depends_on:
  - W1
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_value_lists
  tasks:
  - id: TASK-W2-01
    implements:
    - REQ-25
    - REQ-26
    - REQ-27
    depends_on: []
    files:
    - path: src/database/postgres/schema/value_list_schema.py
      action: create
    - path: src/database/postgres/repository/value_list_repository.py
      action: create
    - path: src/models/value_list_models.py
      action: create
    - path: tests/unit/database/test_value_list_repository.py
      action: create
    exit:
      criteria:
      - Duplicate name insert is rejected and the existing value identified
      - Empty list state is valid
      - A migration revision is generated by the create script
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_value_list_repository.py -q
        expected: exit 0; Postgres cases pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-01
  - id: TASK-W2-02
    implements:
    - REQ-26
    - REQ-27
    - REQ-28
    - REQ-37
    depends_on:
    - TASK-W2-01
    files:
    - path: src/business_services/value_list_service.py
      action: create
    - path: tests/unit/business_services/test_value_list_service.py
      action: create
    exit:
      criteria:
      - Retire or merge of a value in use without a replacement is rejected
      - Affected projects carry the replacement exactly once and filter by it returns them
      - Rejected request reads `rejected` and the project keeps its value
      - Retire/merge audit entry committed in the same transaction
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_value_list_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-02
  - id: TASK-W2-03
    implements:
    - REQ-25
    - REQ-26
    - REQ-27
    - REQ-28
    depends_on:
    - TASK-W2-02
    files:
    - path: src/api/v1/value_list_routes.py
      action: create
    - path: tests/unit/api/test_value_list_routes.py
      action: create
    exit:
      criteria:
      - Non-admin list changes return 403; owner can request and read only their own request's status; admin sees pending requests with requester
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api/test_value_list_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-03
  - id: TASK-W2-04
    implements:
    - REQ-25
    - REQ-26
    - REQ-27
    - REQ-28
    depends_on:
    - TASK-W2-03
    files:
    - path: tests/verify/verify_value_lists.py
      action: create
    - path: tests/fixtures/cap-08-value-lists/lists.json
      action: create
    - path: tests/fixtures/j-10-value-request/request_flow.json
      action: create
    exit:
      criteria:
      - Seed-and-use from an empty list state succeeds
      - Rename shows on a project using the value; merge moves projects to the replacement; owner request approved → value choosable, rejected → status `rejected`
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_value_lists
        expected: exit 0; PASS per flow
        evidence_expected: wave-accepted on tip
  - id: TASK-W2-05
    implements:
    - REQ-25
    depends_on:
    - TASK-W2-04
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W2 behavior; index row overwritten in place
      proof:
        kind: review
        review: PE reviews docs against W2 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W2.md § TASK-W2-05
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_value_lists
      covers:
      - CAP-08
      - J-10
      - REQ-25
      - REQ-26
      - REQ-27
      - REQ-28
      dependencies:
      - Postgres up and migrated to head
      fixtures:
      - tests/fixtures/cap-08-value-lists/lists.json
      - tests/fixtures/j-10-value-request/request_flow.json
      prerequisites:
      - Admin and owner test identities with tokens
      - Migrations applied to head by a human
      safe_test_data:
      - List values prefixed `SMOKE-`
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_value_lists`
      expected_observations:
      - Exit 0; PASS for add, duplicate rejection, rename, retire/merge with replacement, request approve and reject
      evidence_expected: wave-accepted on tip
      cleanup:
      - Delete `SMOKE-` values and requests via the helper teardown
      stop_conditions:
      - Retire without replacement accepted, or a project left without a value → stop; do not start W3
  body: |
    ## Wave goal

    Admins maintain domain, industry and tech-stack lists (add, rename, retire, merge with replacement); owners request missing values and read the outcome (CAP-08, J-10).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W2-01 | REQ-25, REQ-26, REQ-27 | — | Duplicate name insert is rejected and the existing value identified; Empty list state is valid; A migration revision is generated by the create script | command/.venv/bin/pytest tests/unit/database/test_value_list_repository.py -q |
    | TASK-W2-02 | REQ-26, REQ-27, REQ-28, REQ-37 | TASK-W2-01 | Retire or merge of a value in use without a replacement is rejected; Affected projects carry the replacement exactly once and filter by it returns them; Rejected request reads `rejected` and the project keeps its value; Retire/merge audit entry committed in the same transaction | command/.venv/bin/pytest tests/unit/business_services/test_value_list_service.py -q |
    | TASK-W2-03 | REQ-25, REQ-26, REQ-27, REQ-28 | TASK-W2-02 | Non-admin list changes return 403; owner can request and read only their own request's status; admin sees pending requests with requester | command/.venv/bin/pytest tests/unit/api/test_value_list_routes.py -q |
    | TASK-W2-04 | REQ-25, REQ-26, REQ-27, REQ-28 | TASK-W2-03 | Seed-and-use from an empty list state succeeds; Rename shows on a project using the value; merge moves projects to the replacement; owner request approved → value choosable, rejected → status `rejected` | command/.venv/bin/python -m tests.verify.verify_value_lists |
    | TASK-W2-05 | REQ-25 | TASK-W2-04 | As-built detail lists W2 behavior; index row overwritten in place | review/PE reviews docs against W2 code on the same PR |

    ## Done when

    - [ ] All W2 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_value_lists` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W3
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W3] Project records: create, edit, back-fill, planned end date, links, masking, conflicts'
  depends_on:
  - W2
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_records
  tasks:
  - id: TASK-W3-01
    implements:
    - REQ-02
    - REQ-04
    - REQ-22
    - REQ-25
    depends_on: []
    files:
    - path: src/models/project_write_models.py
      action: create
    - path: tests/unit/models/test_project_write_models.py
      action: create
    exit:
      criteria:
      - Missing mandatory fields are each named in the structured 422 detail
      - An approximate/unknown date marker satisfies presence
      - Actual end before start, planned end before start rejected; planned end in the past accepted
      - Confidential flag without descriptor rejected; industry exactly one, domain and tech stack one or more
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/models/test_project_write_models.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-01
  - id: TASK-W3-02
    implements:
    - REQ-05
    - REQ-36
    depends_on: []
    files:
    - path: src/database/postgres/schema/planned_end_history_schema.py
      action: create
    - path: src/database/postgres/repository/project_repository.py
      action: modify
    - path: src/exceptions/conflict_exceptions.py
      action: create
    - path: tests/unit/database/test_conflict_marker.py
      action: create
    exit:
      criteria:
      - 'Two sessions updating from the same version: first commits, second raises `ConflictError` and stored data is the first save'
      - Version increments inside every committed write
      - Each planned-end change stores previous date, actor and time
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_conflict_marker.py -q
        expected: exit 0; two-session Postgres case passes
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-02
  - id: TASK-W3-03
    implements:
    - REQ-01
    - REQ-03
    - REQ-04
    - REQ-05
    - REQ-24
    - REQ-37
    depends_on:
    - TASK-W3-01
    - TASK-W3-02
    files:
    - path: src/business_services/project_service.py
      action: create
    - path: tests/unit/business_services/test_project_service.py
      action: create
    exit:
      criteria:
      - Non-owner non-admin edit rejected with 403, record unchanged and denial logged
      - Admin edit saved with last-edited-by; Commercial fields not editable by a non-leadership admin
      - Back-fill creates a past record with the marker and final team
      - Audit entry commits with the change; audit failure rolls the change back
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_project_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-03
  - id: TASK-W3-04
    implements:
    - REQ-31
    depends_on:
    - TASK-W3-03
    files:
    - path: src/database/postgres/schema/link_schema.py
      action: create
    - path: src/database/postgres/repository/link_repository.py
      action: create
    - path: src/business_services/link_service.py
      action: create
    - path: tests/unit/business_services/test_link_service.py
      action: create
    exit:
      criteria:
      - Owner or admin can manage links; other callers get 403
      - The service never dereferences a link target
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_link_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-04
  - id: TASK-W3-05
    implements:
    - REQ-01
    - REQ-02
    - REQ-03
    - REQ-05
    - REQ-31
    - REQ-36
    depends_on:
    - TASK-W3-03
    - TASK-W3-04
    files:
    - path: src/api/v1/project_write_routes.py
      action: create
    - path: src/api/v1/link_routes.py
      action: create
    - path: tests/unit/api/test_project_write_routes.py
      action: create
    exit:
      criteria:
      - Stale `If-Match` returns 412 with a stable conflict code; absent returns 428
      - Read after conflict returns the first save and a fresh ETag
      - Route-coverage test from W1 still passes with the new routes
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-05
  - id: TASK-W3-06
    implements:
    - REQ-22
    - REQ-23
    - REQ-05
    depends_on:
    - TASK-W3-05
    files:
    - path: tests/unit/business_services/test_confidential_masking.py
      action: create
    exit:
      criteria:
      - Basic-only viewer receives the descriptor and the real client name is absent from every response body and derived text
      - Planned-end-date history is absent at Basic and present at Team
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_confidential_masking.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-06
  - id: TASK-W3-07
    implements:
    - REQ-01
    - REQ-03
    - REQ-04
    - REQ-05
    - REQ-23
    - REQ-24
    - REQ-36
    depends_on:
    - TASK-W3-06
    files:
    - path: tests/verify/verify_records.py
      action: create
    - path: tests/fixtures/cap-01-records/records.json
      action: create
    - path: tests/fixtures/j-01-backfill/backfill.json
      action: create
    exit:
      criteria:
      - Admin creates an active record and a back-filled past record; both listed to an employee at Basic tier
      - Second save with a stale `If-Match` gets 412 and the first save persists
      - Confidential record shows the descriptor to a Basic-only identity
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_records
        expected: exit 0; PASS per probe
        evidence_expected: wave-accepted on tip
  - id: TASK-W3-08
    implements:
    - REQ-01
    depends_on:
    - TASK-W3-07
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W3 behavior; index row overwritten in place
      proof:
        kind: review
        review: PE reviews docs against W3 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W3.md § TASK-W3-08
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_records
      covers:
      - CAP-01
      - CAP-07
      - J-01
      - REQ-01
      - REQ-03
      - REQ-04
      - REQ-05
      - REQ-23
      - REQ-24
      - REQ-36
      dependencies:
      - Postgres up and migrated to head
      - W2 value lists seeded by the script
      fixtures:
      - tests/fixtures/cap-01-records/records.json
      - tests/fixtures/j-01-backfill/backfill.json
      prerequisites:
      - Admin, owner and Basic-only test identities
      - Migrations applied to head by a human
      safe_test_data:
      - Projects prefixed `SMOKE-`; confidential client name is a synthetic string
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_records`
      expected_observations:
      - Exit 0; PASS for create, back-fill, owner edit, stale-ETag 412, descriptor for Basic-only viewer
      evidence_expected: wave-accepted on tip
      cleanup:
      - Remove `SMOKE-` projects via the seed helper teardown
      stop_conditions:
      - Real client name visible to the Basic-only identity, or a stale save accepted → stop; do not start W4
  body: |
    ## Wave goal

    Admins and owners create and maintain records with mandatory-field, date and list validation; every write is permission-checked, version-checked and audited; confidential projects show only the descriptor to Basic viewers (CAP-01, CAP-07, J-01).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W3-01 | REQ-02, REQ-04, REQ-22, REQ-25 | — | Missing mandatory fields are each named in the structured 422 detail; An approximate/unknown date marker satisfies presence; Actual end before start, planned end before start rejected; planned end in the past accepted; Confidential flag without descriptor rejected; industry exactly one, domain and tech stack one or more | command/.venv/bin/pytest tests/unit/models/test_project_write_models.py -q |
    | TASK-W3-02 | REQ-05, REQ-36 | — | Two sessions updating from the same version: first commits, second raises `ConflictError` and stored data is the first save; Version increments inside every committed write; Each planned-end change stores previous date, actor and time | command/.venv/bin/pytest tests/unit/database/test_conflict_marker.py -q |
    | TASK-W3-03 | REQ-01, REQ-03, REQ-04, REQ-05, REQ-24, REQ-37 | TASK-W3-01, TASK-W3-02 | Non-owner non-admin edit rejected with 403, record unchanged and denial logged; Admin edit saved with last-edited-by; Commercial fields not editable by a non-leadership admin; Back-fill creates a past record with the marker and final team; Audit entry commits with the change; audit failure rolls the change back | command/.venv/bin/pytest tests/unit/business_services/test_project_service.py -q |
    | TASK-W3-04 | REQ-31 | TASK-W3-03 | Owner or admin can manage links; other callers get 403; The service never dereferences a link target | command/.venv/bin/pytest tests/unit/business_services/test_link_service.py -q |
    | TASK-W3-05 | REQ-01, REQ-02, REQ-03, REQ-05, REQ-31, REQ-36 | TASK-W3-03, TASK-W3-04 | Stale `If-Match` returns 412 with a stable conflict code; absent returns 428; Read after conflict returns the first save and a fresh ETag; Route-coverage test from W1 still passes with the new routes | command/.venv/bin/pytest tests/unit/api -q |
    | TASK-W3-06 | REQ-22, REQ-23, REQ-05 | TASK-W3-05 | Basic-only viewer receives the descriptor and the real client name is absent from every response body and derived text; Planned-end-date history is absent at Basic and present at Team | command/.venv/bin/pytest tests/unit/business_services/test_confidential_masking.py -q |
    | TASK-W3-07 | REQ-01, REQ-03, REQ-04, REQ-05, REQ-23, REQ-24, REQ-36 | TASK-W3-06 | Admin creates an active record and a back-filled past record; both listed to an employee at Basic tier; Second save with a stale `If-Match` gets 412 and the first save persists; Confidential record shows the descriptor to a Basic-only identity | command/.venv/bin/python -m tests.verify.verify_records |
    | TASK-W3-08 | REQ-01 | TASK-W3-07 | As-built detail lists W3 behavior; index row overwritten in place | review/PE reviews docs against W3 code on the same PR |

    ## Done when

    - [ ] All W3 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_records` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W4
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W4] Team membership, closure handover and final team'
  depends_on:
  - W3
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_team
  tasks:
  - id: TASK-W4-01
    implements:
    - REQ-10
    depends_on: []
    files:
    - path: src/business_services/employee_lookup_service.py
      action: create
    - path: src/api/v1/employee_routes.py
      action: create
    - path: src/infra_services/directory_client_service.py
      action: modify
    - path: src/models/directory_models.py
      action: modify
    - path: tests/unit/api/test_employee_routes.py
      action: create
    exit:
      criteria:
      - Response carries only employee id and display name; exited people never appear
      - Directory failure returns denial, no data
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api/test_employee_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-01
  - id: TASK-W4-02
    implements:
    - REQ-10
    - REQ-11
    depends_on:
    - TASK-W4-01
    files:
    - path: src/business_services/membership_service.py
      action: create
    - path: src/database/postgres/schema/membership_schema.py
      action: modify
    - path: src/database/postgres/repository/membership_repository.py
      action: modify
    - path: tests/unit/business_services/test_membership_service.py
      action: create
    exit:
      criteria:
      - Added person gets Team on the next request; rolled-off person reads at the tier the matrix still gives
      - Team history row carries role and start/end dates
      - Non-owner non-admin add or roll-off rejected
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_membership_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-02
  - id: TASK-W4-03
    implements:
    - REQ-09
    - REQ-12
    - REQ-03
    - REQ-37
    depends_on:
    - TASK-W4-02
    files:
    - path: src/database/postgres/schema/handover_schema.py
      action: create
    - path: src/database/postgres/repository/handover_repository.py
      action: create
    - path: src/business_services/handover_service.py
      action: create
    - path: src/models/handover_models.py
      action: create
    - path: tests/unit/business_services/test_handover_service.py
      action: create
    exit:
      criteria:
      - Close with a missing handover field is rejected naming each field and status is unchanged
      - Successful close makes active members the final team, status past, planned end date retained
      - Emptying a mandatory handover field is rejected; no delete operation exists; each edit audit-logged with before/after
      - Adding a final-team member grants Team and removing revokes it on the next request; exited person has no access whatever the final team says
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_handover_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-03
  - id: TASK-W4-04
    implements:
    - REQ-09
    - REQ-10
    - REQ-11
    - REQ-12
    depends_on:
    - TASK-W4-03
    files:
    - path: src/api/v1/team_routes.py
      action: create
    - path: src/api/v1/handover_routes.py
      action: create
    - path: tests/unit/api/test_team_handover_routes.py
      action: create
    exit:
      criteria:
      - Close route requires `If-Match`; routes pass through projection (route-coverage test green)
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-04
  - id: TASK-W4-05
    implements:
    - REQ-09
    - REQ-10
    - REQ-11
    - REQ-12
    depends_on:
    - TASK-W4-04
    files:
    - path: tests/verify/verify_team.py
      action: create
    - path: tests/fixtures/cap-03-team/team_flow.json
      action: create
    - path: tests/fixtures/j-04-closure/closure_flow.json
      action: create
    exit:
      criteria:
      - Owner adds a joiner who then reads at Team; member of two projects gets Team on both and Basic elsewhere
      - Roll-off drops the member to Basic on the next request
      - Close with incomplete handover rejected; complete close makes the final team keep Team; removing a final-team member revokes Team
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_team
        expected: exit 0; PASS per journey
        evidence_expected: wave-accepted on tip
  - id: TASK-W4-06
    implements:
    - REQ-10
    depends_on:
    - TASK-W4-05
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W4 behavior; index row overwritten in place
      proof:
        kind: review
        review: PE reviews docs against W4 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W4.md § TASK-W4-06
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_team
      covers:
      - CAP-03
      - CAP-04
      - J-03
      - J-04
      - J-05
      - REQ-09
      - REQ-10
      - REQ-11
      - REQ-12
      dependencies:
      - Postgres up and migrated to head
      - Directory test tenant reachable
      fixtures:
      - tests/fixtures/cap-03-team/team_flow.json
      - tests/fixtures/j-04-closure/closure_flow.json
      prerequisites:
      - Owner, joiner, second-project member, admin identities with tokens
      safe_test_data:
      - Projects prefixed `SMOKE-`; synthetic handover text
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_team`
      expected_observations:
      - Exit 0; PASS for J-03, J-04 and J-05 steps incl. incomplete-handover rejection
      evidence_expected: wave-accepted on tip
      cleanup:
      - Remove `SMOKE-` projects, members and handovers via the helper teardown (handover rows via direct teardown only; the service has no delete)
      stop_conditions:
      - Rolled-off member still reads Team on the next request, or close succeeds with a missing field → stop; do not start W5
  body: |
    ## Wave goal

    Owners add and roll off members; closing requires a complete handover; active members become the final team and keep Team access while employed; closed-project team changes are audited (CAP-03, CAP-04; J-03, J-04, J-05). Adds employee lookup (TDD §3.6).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W4-01 | REQ-10 | — | Response carries only employee id and display name; exited people never appear; Directory failure returns denial, no data | command/.venv/bin/pytest tests/unit/api/test_employee_routes.py -q |
    | TASK-W4-02 | REQ-10, REQ-11 | TASK-W4-01 | Added person gets Team on the next request; rolled-off person reads at the tier the matrix still gives; Team history row carries role and start/end dates; Non-owner non-admin add or roll-off rejected | command/.venv/bin/pytest tests/unit/business_services/test_membership_service.py -q |
    | TASK-W4-03 | REQ-09, REQ-12, REQ-03, REQ-37 | TASK-W4-02 | Close with a missing handover field is rejected naming each field and status is unchanged; Successful close makes active members the final team, status past, planned end date retained; Emptying a mandatory handover field is rejected; no delete operation exists; each edit audit-logged with before/after; Adding a final-team member grants Team and removing revokes it on the next request; exited person has no access whatever the final team says | command/.venv/bin/pytest tests/unit/business_services/test_handover_service.py -q |
    | TASK-W4-04 | REQ-09, REQ-10, REQ-11, REQ-12 | TASK-W4-03 | Close route requires `If-Match`; routes pass through projection (route-coverage test green) | command/.venv/bin/pytest tests/unit/api -q |
    | TASK-W4-05 | REQ-09, REQ-10, REQ-11, REQ-12 | TASK-W4-04 | Owner adds a joiner who then reads at Team; member of two projects gets Team on both and Basic elsewhere; Roll-off drops the member to Basic on the next request; Close with incomplete handover rejected; complete close makes the final team keep Team; removing a final-team member revokes Team | command/.venv/bin/python -m tests.verify.verify_team |
    | TASK-W4-06 | REQ-10 | TASK-W4-05 | As-built detail lists W4 behavior; index row overwritten in place | review/PE reviews docs against W4 code on the same PR |

    ## Done when

    - [ ] All W4 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_team` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W5
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W5] Ownership, custodians, leadership and Commercial-access approval'
  depends_on:
  - W4
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_ownership
  tasks:
  - id: TASK-W5-01
    implements:
    - REQ-13
    - REQ-14
    - REQ-30
    - REQ-37
    depends_on: []
    files:
    - path: src/business_services/ownership_service.py
      action: create
    - path: tests/unit/business_services/test_ownership_service.py
      action: create
    exit:
      criteria:
      - Successor or new owner who is not a current employee is rejected
      - Previous owner loses Commercial, keeps Team only while an active member (or in the final team on a closed project) and stays in team history
      - Admin-completed handover is recorded as done by the admin on the person's behalf and the record always has an owner
      - Reassignment and admin-completed handover write audit entries
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_ownership_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-01
  - id: TASK-W5-02
    implements:
    - REQ-29
    - REQ-35
    - REQ-37
    depends_on:
    - TASK-W5-01
    files:
    - path: src/database/postgres/schema/access_request_schema.py
      action: create
    - path: src/database/postgres/repository/access_request_repository.py
      action: create
    - path: src/business_services/access_request_service.py
      action: create
    - path: src/business_services/entitlement_service.py
      action: modify
    - path: tests/unit/business_services/test_access_request_service.py
      action: create
    exit:
      criteria:
      - Admin made owner/custodian is delivered no Commercial field until a leadership user approves
      - Pending request is withdrawn (audited with reason) when the admin stops being owner/custodian, stops being admin or gains leadership, and cannot then be approved
      - Denied request can be re-raised by the admin owner; approval and denial audit-logged
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_access_request_service.py -q
        expected: exit 0; migration generated via create script
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-02
  - id: TASK-W5-03
    implements:
    - REQ-32
    - REQ-33
    - REQ-37
    depends_on:
    - TASK-W5-02
    files:
    - path: src/business_services/leadership_service.py
      action: create
    - path: src/database/postgres/schema/leadership_schema.py
      action: create
    - path: src/database/postgres/repository/leadership_repository.py
      action: create
    - path: tests/unit/business_services/test_leadership_service.py
      action: create
    exit:
      criteria:
      - Next request after grant or revoke reflects the new tier
      - Revoking leadership from an admin owner/custodian raises a pending request
      - No operation grants or removes admin rights
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_leadership_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-03
  - id: TASK-W5-04
    implements:
    - REQ-13
    - REQ-14
    - REQ-29
    - REQ-30
    - REQ-32
    - REQ-35
    depends_on:
    - TASK-W5-03
    files:
    - path: src/api/v1/ownership_routes.py
      action: create
    - path: src/api/v1/access_request_routes.py
      action: create
    - path: src/api/v1/leadership_routes.py
      action: create
    - path: tests/unit/api/test_ownership_access_routes.py
      action: create
    exit:
      criteria:
      - Only leadership lists and decides requests (403 + denial otherwise)
      - Route-coverage and no-admin-grant tests still pass
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-04
  - id: TASK-W5-05
    implements:
    - REQ-29
    - REQ-13
    - REQ-30
    depends_on:
    - TASK-W5-04
    files:
    - path: tests/unit/business_services/test_entitlement_matrix.py
      action: modify
    exit:
      criteria:
      - Each approval state (none, pending, approved, denied, withdrawn) × viewer role cell asserts the delivered tier
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-05
  - id: TASK-W5-06
    implements:
    - REQ-13
    - REQ-14
    - REQ-29
    - REQ-30
    - REQ-35
    depends_on:
    - TASK-W5-05
    files:
    - path: tests/verify/verify_ownership.py
      action: create
    - path: tests/fixtures/j-06-ownership/ownership_flow.json
      action: create
    - path: tests/fixtures/j-09-commercial-access/access_flow.json
      action: create
    exit:
      criteria:
      - Outgoing owner names a successor and the successor is owner; an exited-owner project gets a custodian and admin-completed handover
      - Admin custodian without leadership receives no Commercial; after leadership approval receives it
      - Leadership reads all tiers; admin reads Basic and Team
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_ownership
        expected: exit 0; PASS per journey
        evidence_expected: wave-accepted on tip
  - id: TASK-W5-07
    implements:
    - REQ-29
    depends_on:
    - TASK-W5-06
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W5 behavior; index row overwritten in place
      proof:
        kind: review
        review: PE reviews docs against W5 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W5.md § TASK-W5-07
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_ownership
      covers:
      - CAP-02
      - CAP-04
      - J-06
      - J-09
      - REQ-13
      - REQ-14
      - REQ-29
      - REQ-30
      - REQ-35
      dependencies:
      - Postgres up and migrated to head
      - Directory test tenant with an exited test identity
      fixtures:
      - tests/fixtures/j-06-ownership/ownership_flow.json
      - tests/fixtures/j-09-commercial-access/access_flow.json
      prerequisites:
      - Leadership, admin (non-leadership), owner, successor and exited identities with tokens
      safe_test_data:
      - Projects prefixed `SMOKE-`; synthetic Commercial values
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_ownership`
      expected_observations:
      - Exit 0; PASS for successor, custodian, Commercial withheld then delivered after approval, leadership all-tier read
      human_observations:
      - locus: Audit table → approval, denial and handover rows
        expect: Actor, time, event type present for each
        covers:
        - CAP-02
      evidence_expected: wave-accepted on tip
      cleanup:
      - Remove `SMOKE-` projects, requests and leadership grants via the helper teardown
      stop_conditions:
      - Commercial field delivered to an unapproved admin owner at any point → stop; do not start W6
  body: |
    ## Wave goal

    Ownership never lapses (successor, reassignment, custodian, admin-completed handover); leadership is granted and revoked with audit; an admin who owns or is custodian gets Commercial only after leadership approval, with requests raised, listed, decided and withdrawn per spec (J-06, J-09).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W5-01 | REQ-13, REQ-14, REQ-30, REQ-37 | — | Successor or new owner who is not a current employee is rejected; Previous owner loses Commercial, keeps Team only while an active member (or in the final team on a closed project) and stays in team history; Admin-completed handover is recorded as done by the admin on the person's behalf and the record always has an owner; Reassignment and admin-completed handover write audit entries | command/.venv/bin/pytest tests/unit/business_services/test_ownership_service.py -q |
    | TASK-W5-02 | REQ-29, REQ-35, REQ-37 | TASK-W5-01 | Admin made owner/custodian is delivered no Commercial field until a leadership user approves; Pending request is withdrawn (audited with reason) when the admin stops being owner/custodian, stops being admin or gains leadership, and cannot then be approved; Denied request can be re-raised by the admin owner; approval and denial audit-logged | command/.venv/bin/pytest tests/unit/business_services/test_access_request_service.py -q |
    | TASK-W5-03 | REQ-32, REQ-33, REQ-37 | TASK-W5-02 | Next request after grant or revoke reflects the new tier; Revoking leadership from an admin owner/custodian raises a pending request; No operation grants or removes admin rights | command/.venv/bin/pytest tests/unit/business_services/test_leadership_service.py -q |
    | TASK-W5-04 | REQ-13, REQ-14, REQ-29, REQ-30, REQ-32, REQ-35 | TASK-W5-03 | Only leadership lists and decides requests (403 + denial otherwise); Route-coverage and no-admin-grant tests still pass | command/.venv/bin/pytest tests/unit/api -q |
    | TASK-W5-05 | REQ-29, REQ-13, REQ-30 | TASK-W5-04 | Each approval state (none, pending, approved, denied, withdrawn) × viewer role cell asserts the delivered tier | command/.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q |
    | TASK-W5-06 | REQ-13, REQ-14, REQ-29, REQ-30, REQ-35 | TASK-W5-05 | Outgoing owner names a successor and the successor is owner; an exited-owner project gets a custodian and admin-completed handover; Admin custodian without leadership receives no Commercial; after leadership approval receives it; Leadership reads all tiers; admin reads Basic and Team | command/.venv/bin/python -m tests.verify.verify_ownership |
    | TASK-W5-07 | REQ-29 | TASK-W5-06 | As-built detail lists W5 behavior; index row overwritten in place | review/PE reviews docs against W5 code on the same PR |

    ## Done when

    - [ ] All W5 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_ownership` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W6
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W6] Tier-safe search and filters'
  depends_on:
  - W5
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_search
  tasks:
  - id: TASK-W6-01
    implements:
    - REQ-16
    - REQ-23
    depends_on: []
    files:
    - path: src/database/postgres/schema/project_schema.py
      action: modify
    - path: tests/unit/database/test_search_columns.py
      action: create
    exit:
      criteria:
      - Basic vector contains only Basic-tier text; the real client name of a confidential project is in no vector below its tier
      - A migration revision is generated by the create script
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_search_columns.py -q
        expected: exit 0; Postgres cases pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-01
  - id: TASK-W6-02
    implements:
    - REQ-15
    - REQ-16
    - REQ-23
    depends_on:
    - TASK-W6-01
    files:
    - path: src/database/postgres/repository/search_repository.py
      action: create
    - path: src/models/search_models.py
      action: create
    - path: tests/unit/database/test_search_repository.py
      action: create
    exit:
      criteria:
      - A term present only in Team or Commercial fields returns no row, count or facet for a Basic-only caller
      - A masked client name never matches for a Basic-only caller
      - Date-range, tech-stack-includes and OR/AND cases pass
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/database/test_search_repository.py -q
        expected: exit 0; Postgres seeded hidden-only-term cases pass
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-02
  - id: TASK-W6-03
    implements:
    - REQ-15
    - REQ-16
    depends_on:
    - TASK-W6-02
    files:
    - path: src/business_services/search_service.py
      action: create
    - path: src/api/v1/search_routes.py
      action: create
    - path: tests/unit/business_services/test_search_service.py
      action: create
    - path: tests/unit/api/test_search_routes.py
      action: create
    exit:
      criteria:
      - Search hits are tier response types; route-coverage test green
      - Empty result names which filters produced no match using only visible rows
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_search_service.py tests/unit/api/test_search_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-03
  - id: TASK-W6-04
    implements:
    - REQ-15
    - REQ-16
    - REQ-23
    depends_on:
    - TASK-W6-03
    files:
    - path: tests/verify/verify_search.py
      action: create
    - path: tests/verify/verify_search_load.py
      action: create
    - path: tests/fixtures/cap-05-search/search_cases.json
      action: create
    - path: tests/fixtures/j-02-search-journey/journey.json
      action: create
    - path: tests/fixtures/cap-05-search/load_seed_spec.json
      action: create
    exit:
      criteria:
      - Basic-only identity searching a Team-only or masked-client term gets zero hits, counts and facets
      - Filter combinations return expected membership
      - Load check reports p95 ≤ 2 s on the seeded dataset (or records the measured value and raises Q-08)
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_search
        expected: exit 0; PASS lines; load result recorded in the wave-acceptance evidence
        evidence_expected: wave-accepted on tip
  - id: TASK-W6-05
    implements:
    - REQ-15
    depends_on:
    - TASK-W6-04
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    exit:
      criteria:
      - As-built detail lists W6 behavior and the measured p95; index row overwritten in place
      proof:
        kind: review
        review: PE reviews docs against W6 code on the same PR
        expected: docs match shipped behavior
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W6.md § TASK-W6-05
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_search
      covers:
      - CAP-05
      - J-02
      - REQ-15
      - REQ-16
      - REQ-23
      dependencies:
      - Postgres up and migrated to head with search columns
      fixtures:
      - tests/fixtures/cap-05-search/search_cases.json
      - tests/fixtures/j-02-search-journey/journey.json
      - tests/fixtures/cap-05-search/load_seed_spec.json
      prerequisites:
      - Basic-only, member and admin identities
      - Seeded dataset of 10,000 synthetic projects loaded by the seed helper
      safe_test_data:
      - Projects prefixed `SMOKE-`; load dataset on a disposable database only
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_search`
      - Run `.venv/bin/python -m tests.verify.verify_search_load` against the seeded dataset and record p95
      expected_observations:
      - Exit 0; PASS for hidden-only term, masked client, filters, empty-reason; load p95 ≤ 2 s or value recorded
      human_observations:
      - locus: Load-check output → p95 and error rate at 100 concurrent users
        expect: p95 ≤ 2 s, zero 5xx
        covers:
        - CAP-05
      evidence_expected: wave-accepted on tip
      cleanup:
      - Drop the seeded load dataset and `SMOKE-` rows
      stop_conditions:
      - Any hit, count or facet derived from hidden content for a Basic-only caller → stop; do not start W7
  body: |
    ## Wave goal

    Free-text search and filters return only what the viewer's tier allows; counts, facets, snippets and the empty-result breakdown reveal nothing above tier; p95 ≤ 2 s at 10,000 projects and 100 concurrent users (CAP-05, J-02).

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W6-01 | REQ-16, REQ-23 | — | Basic vector contains only Basic-tier text; the real client name of a confidential project is in no vector below its tier; A migration revision is generated by the create script | command/.venv/bin/pytest tests/unit/database/test_search_columns.py -q |
    | TASK-W6-02 | REQ-15, REQ-16, REQ-23 | TASK-W6-01 | A term present only in Team or Commercial fields returns no row, count or facet for a Basic-only caller; A masked client name never matches for a Basic-only caller; Date-range, tech-stack-includes and OR/AND cases pass | command/.venv/bin/pytest tests/unit/database/test_search_repository.py -q |
    | TASK-W6-03 | REQ-15, REQ-16 | TASK-W6-02 | Search hits are tier response types; route-coverage test green; Empty result names which filters produced no match using only visible rows | command/.venv/bin/pytest tests/unit/business_services/test_search_service.py tests/unit/api/test_search_routes.py -q |
    | TASK-W6-04 | REQ-15, REQ-16, REQ-23 | TASK-W6-03 | Basic-only identity searching a Team-only or masked-client term gets zero hits, counts and facets; Filter combinations return expected membership; Load check reports p95 ≤ 2 s on the seeded dataset (or records the measured value and raises Q-08) | command/.venv/bin/python -m tests.verify.verify_search |
    | TASK-W6-05 | REQ-15 | TASK-W6-04 | As-built detail lists W6 behavior and the measured p95; index row overwritten in place | review/PE reviews docs against W6 code on the same PR |

    ## Done when

    - [ ] All W6 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_search` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
- id: W7
  kind: issue
  repo: projcat-api
  title: '[INIT-PROJCAT-001 W7] Freshness, overdue tracking, coverage view and CTR-01 close-out'
  depends_on:
  - W6
  codebase: projcat-api
  spec_path: docs/specification/product/INIT-PROJCAT-001.md
  verify_command: .venv/bin/python -m tests.verify.verify_freshness
  tasks:
  - id: TASK-W7-01
    implements:
    - REQ-17
    - REQ-18
    - REQ-19
    - REQ-20
    depends_on: []
    files:
    - path: src/infra_services/clock_service.py
      action: create
    - path: src/business_services/freshness_service.py
      action: create
    - path: src/business_services/tier_projection_service.py
      action: modify
    - path: src/models/project_models.py
      action: modify
    - path: tests/unit/business_services/test_freshness_service.py
      action: create
    exit:
      criteria:
      - Due date = confirmation (or creation) date + 90 days, delivered only to owner and admins
      - Stale flag with last-confirmed date for every viewer past due; overdue flag from the day after planned end, cleared only while planned end is today or later
      - Boundary-day cases pass with an injected clock
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_freshness_service.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-01
  - id: TASK-W7-02
    implements:
    - REQ-18
    - REQ-19
    - REQ-20
    depends_on:
    - TASK-W7-01
    files:
    - path: src/api/v1/review_routes.py
      action: create
    - path: tests/unit/api/test_review_routes.py
      action: create
    exit:
      criteria:
      - Owner confirm updates last-confirmed, clears stale and recomputes due; non-owner rejected
      - Stale and overdue indicators appear on record, list and search result for every viewer
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/api/test_review_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-02
  - id: TASK-W7-03
    implements:
    - REQ-21
    - REQ-34
    - REQ-20
    depends_on:
    - TASK-W7-01
    files:
    - path: src/business_services/coverage_service.py
      action: create
    - path: src/models/coverage_models.py
      action: create
    - path: src/api/v1/coverage_routes.py
      action: create
    - path: tests/unit/business_services/test_coverage_service.py
      action: create
    - path: tests/unit/api/test_coverage_routes.py
      action: create
    exit:
      criteria:
      - Measure (a) uses the planned end date as recorded at period start; in-period reschedules do not remove a project; grace-pending projects are listed and excluded from the denominator
      - Measure (b) is the % of active records stale at period end; each measure lists the projects behind it
      - Records whose owner exited and active members who exited are listed until custodian assigned or roll-off
      - Non-admin access returns 403 and a denial entry
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/business_services/test_coverage_service.py tests/unit/api/test_coverage_routes.py -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-03
  - id: TASK-W7-04
    implements:
    - REQ-06
    - REQ-36
    depends_on:
    - TASK-W7-02
    - TASK-W7-03
    files:
    - path: tests/unit/contract/test_ctr01_surface.py
      action: create
    - path: tests/unit/contract/ctr01_schema_snapshot.json
      action: create
    exit:
      criteria:
      - Test fails when an operation in the set is missing or an undeclared project-returning operation appears
      - Test fails when a field changes tier or is removed; passes when a field is added
      proof:
        kind: command
        command: .venv/bin/pytest tests/unit/contract -q
        expected: exit 0
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-04
  - id: TASK-W7-05
    implements:
    - REQ-18
    - REQ-19
    - REQ-20
    - REQ-21
    - REQ-34
    depends_on:
    - TASK-W7-04
    files:
    - path: tests/verify/verify_freshness.py
      action: create
    - path: tests/verify/verify_ownership.py
      action: modify
    - path: tests/fixtures/cap-06-freshness/freshness_cases.json
      action: create
    - path: tests/fixtures/j-07-review/review_flow.json
      action: create
    - path: tests/fixtures/j-08-overdue/overdue_flow.json
      action: create
    exit:
      criteria:
      - A record seeded past due shows stale to a Basic-only viewer and clears after owner confirm
      - A seeded past-planned-end active project shows overdue and moving the date to the future clears it
      - Coverage view for a chosen period returns measures (a) and (b) with project lists; exited-owner project is listed until a custodian is assigned
      proof:
        kind: command
        command: .venv/bin/python -m tests.verify.verify_freshness
        expected: exit 0; PASS per journey
        evidence_expected: wave-accepted on tip
  - id: TASK-W7-06
    implements:
    - REQ-21
    depends_on:
    - TASK-W7-05
    files:
    - path: docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md
      action: modify
    - path: docs/specification/as-built/implementation-status.md
      action: modify
    - path: README.md
      action: modify
    exit:
      criteria:
      - As-built detail covers every shipped REQ with its verification; index row overwritten in place; README lists operations and the UTC-clock rule
      proof:
        kind: review
        review: PE reviews docs against shipped code on the same PR
        expected: docs match shipped behavior; no deferred REQ shown as live
        evidence_expected: Wave-Execution-INIT-PROJCAT-001-W7.md § TASK-W7-06
  verification:
    check: make check
    unit: make test
    live:
      applicable: true
      mode: smoke
      command: .venv/bin/python -m tests.verify.verify_freshness
      covers:
      - CAP-06
      - J-06
      - J-07
      - J-08
      - REQ-18
      - REQ-19
      - REQ-20
      - REQ-21
      - REQ-34
      dependencies:
      - Postgres up and migrated to head
      - Directory test tenant with an exited test identity
      fixtures:
      - tests/fixtures/cap-06-freshness/freshness_cases.json
      - tests/fixtures/j-07-review/review_flow.json
      - tests/fixtures/j-08-overdue/overdue_flow.json
      prerequisites:
      - Owner, admin, Basic-only and exited identities; seed helper can back-date review and planned-end dates
      safe_test_data:
      - Projects prefixed `SMOKE-` with seeded past dates
      steps:
      - Run `.venv/bin/python -m tests.verify.verify_freshness`
      - Run `.venv/bin/python -m tests.verify.verify_ownership` to confirm the extended exited-owner probe
      expected_observations:
      - Exit 0; PASS for stale and overdue flags, confirm clears stale, coverage measures with project lists, exited-owner listing
      human_observations:
      - locus: Coverage view response → measure (a), measure (b), pending list
        expect: Counts match the seeded fixtures
        covers:
        - CAP-06
      evidence_expected: wave-accepted on tip
      cleanup:
      - Remove `SMOKE-` projects via the seed helper teardown
      stop_conditions:
      - Measure counts disagree with seeded fixtures, or an exited owner is not listed → stop; do not close the initiative
  body: |
    ## Wave goal

    Review due, stale and overdue flags and the coverage view (kill measures, pending, overdue, exited-owner and exited-member lists) work on an injected UTC clock (CAP-06, J-07, J-08); CTR-01 operations are pinned by a contract test.

    ## Tasks (from plan §2) — stable ids for loop-spec / board

    | Task | Implements | Depends on | Exit criteria | Proof |
    |------|------------|------------|---------------|-------|
    | TASK-W7-01 | REQ-17, REQ-18, REQ-19, REQ-20 | — | Due date = confirmation (or creation) date + 90 days, delivered only to owner and admins; Stale flag with last-confirmed date for every viewer past due; overdue flag from the day after planned end, cleared only while planned end is today or later; Boundary-day cases pass with an injected clock | command/.venv/bin/pytest tests/unit/business_services/test_freshness_service.py -q |
    | TASK-W7-02 | REQ-18, REQ-19, REQ-20 | TASK-W7-01 | Owner confirm updates last-confirmed, clears stale and recomputes due; non-owner rejected; Stale and overdue indicators appear on record, list and search result for every viewer | command/.venv/bin/pytest tests/unit/api/test_review_routes.py -q |
    | TASK-W7-03 | REQ-21, REQ-34, REQ-20 | TASK-W7-01 | Measure (a) uses the planned end date as recorded at period start; in-period reschedules do not remove a project; grace-pending projects are listed and excluded from the denominator; Measure (b) is the % of active records stale at period end; each measure lists the projects behind it; Records whose owner exited and active members who exited are listed until custodian assigned or roll-off; Non-admin access returns 403 and a denial entry | command/.venv/bin/pytest tests/unit/business_services/test_coverage_service.py tests/unit/api/test_coverage_routes.py -q |
    | TASK-W7-04 | REQ-06, REQ-36 | TASK-W7-02, TASK-W7-03 | Test fails when an operation in the set is missing or an undeclared project-returning operation appears; Test fails when a field changes tier or is removed; passes when a field is added | command/.venv/bin/pytest tests/unit/contract -q |
    | TASK-W7-05 | REQ-18, REQ-19, REQ-20, REQ-21, REQ-34 | TASK-W7-04 | A record seeded past due shows stale to a Basic-only viewer and clears after owner confirm; A seeded past-planned-end active project shows overdue and moving the date to the future clears it; Coverage view for a chosen period returns measures (a) and (b) with project lists; exited-owner project is listed until a custodian is assigned | command/.venv/bin/python -m tests.verify.verify_freshness |
    | TASK-W7-06 | REQ-21 | TASK-W7-05 | As-built detail covers every shipped REQ with its verification; index row overwritten in place; README lists operations and the UTC-clock rule | review/PE reviews docs against shipped code on the same PR |

    ## Done when

    - [ ] All W7 tasks complete per plan exit proof
    - [ ] `.venv/bin/python -m tests.verify.verify_freshness` passes at wave-acceptance

    ## Spec reference

    docs/specification/product/INIT-PROJCAT-001.md
```

---

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: spec-implementation-plan
  outcome: pass
  artifact:
    path: docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md
  blockers: []
  signals:
    source_freshness: CURRENT
    waves: 8
    tasks: 54
    req_coverage: "38/38"
    p_checks: "P1-P12,P14-P16 PASS; P13 WAIVED by requester (ADR lint-evidence digest not reproducible)"
    workmanifest_contract: pass
    adr_content_lint: "pass 5/5"
    adr_verify_lint_evidence: "fail 5/5 — waived"
    waivers: [P13]
    open_before_merge: [S-1, AF-1, AF-2]
    pm_open_nonblocking: [PM-1, PM-2]
    codegraph: unavailable (greenfield, no src/)
  next_candidates:
    - coding-readiness
  human_checkpoint: true
  external_action: false
  forge:
    action: commit_workspace
    draft: true
    head: chore/INIT-PROJCAT-001-spec-projcat-api
    commit_paths:
      - docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md
```
