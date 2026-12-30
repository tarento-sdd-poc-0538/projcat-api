## Pre-implement — projcat-api / W1 — Identity, entitlement, tier projection and audit foundation

| Field | Value |
|-------|-------|
| Artifact | `docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W1.md` |
| Initiative | INIT-PROJCAT-001 |
| Wave | W1 |
| Date | 2026-12-29 |
| Outcome | `pass` |
| Outcome reason | W0 is merged with a recorded `wave-accepted`, its Ground Report exists, the spec/H1–H3 authority is unchanged, board W1 #5 is In Progress under EPIC #3, the WorkManifest contract is clean for W1, commands resolve, and the wave head is the planned `feature/INIT-*-w1-*` branch at the `develop` tip. Two open items (O-1 DEP-03, O-2 D-1) are carried as risks, not gate failures. |
| Wave head context | Bound by Forge/human context: `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` (local, clean; HEAD `a5bdf6a` == `origin/develop` tip; not yet on the remote) — not opened by this skill |

---

### Gate check (prior wave)

All reads are read-only.

| Item | Required | Status |
|------|----------|--------|
| Branch context (read-only) | Bound head is `develop` or `feature/INIT-*-w{N}-*` — not open `chore/*-spec-*` | **ok** — `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` matches the plan's TASK `Branch` column exactly |
| Spec PR merged | Implementation plan on integration branch | **yes** — PR #2 `MERGED` into `develop`, merge commit `440d459`; plan, spec, TDD and ADR-001…005 on `develop` |
| Coding-readiness at merge | Merged spec PR had `spec-lgtm` on head | **verified** — `gh pr view 2`: label `spec-lgtm`; `headRefOid` `0099ee15…` equals the APPROVED review commit (unchanged from the W0 check) |
| Board seed (read-only) | Wave issue(s) from plan §9 exist; TASK ids present in wave body | **seeded** — EPIC #3 (open) lists W0 #4 (closed) … W7 #11 as sub-issues; W1 = #5, status **In Progress** on "tarento-sdd-poc-0538 Board"; body lists TASK-W1-01…10 |
| WorkManifest contract | `prayog/v1` §9 passes `scripts/workmanifest_contract.py` | **pass for W1** — plain run: "WorkManifest contract passed." With `--base-path .` W1 has no error; 5 `live_coverage_mismatch` errors appear on W2/W3/W4/W6/W7 (see O-3) |
| TASK exit proof | Every wave `TASK-*` has `exit.criteria` + `exit.proof` | **complete** — 10/10 tasks |
| Live-verification contract | P15 applies → `verification.live` + script under `live_verify_dir` + fixtures | **contract** — applicable: yes, mode smoke, command `.venv/bin/python -m tests.verify.verify_access`, covers `CAP-02, REQ-06, REQ-07, REQ-08, REQ-37`; extends the W0 file (overlap check: only `verify_access.py` covers CAP-02) |
| Prove rungs (`CAP-*` / `J-*`) | Listed ids match plan/manifest live covers | **listed** — CAP-02 (no J rung in W1) |
| Fixture packs | Paths under `fixtures_dir` in FILE list / `fixtures[]` | **path** — `tests/fixtures/cap-02-access/seed_projects.json` (FILE-W1-38, new) and `identities.example.json` (exists from W0) |
| Human look-ats | `human_observations` when opaque; else N/A | **listed** — `Audit table → rows for the seeded audited change` → entries carry actor, time, event type, project |
| Plan source freshness | all upstream rows `CURRENT` | **current** — product spec sha256 `e50916ef…4779` recomputed == plan row == ADR-001…005 source digests; spec file unchanged since `22391dc` |
| Impact-map repo scope | revision and scope digest match canonical handoff | **match** — `projcat-meta`: `map_revision: 3`; `prd/INIT-PROJCAT-001.md` sha256 `dbb5484d…c789` == spec H1; last `prd/` commit `a614c99` == G1. H2 `d358ec27…0fa2` carried from spec (map revision unchanged) |
| `check_command` | resolved | **`make check`** (Makefile: `format lint types layers`) |
| `test_command` | resolved | **`make test`** |
| `verify_command` | live script under `live_verify_dir` when P15 applies | **`.venv/bin/python -m tests.verify.verify_access`** — live, not unit-only |
| `ground_command` | resolved or N/A with reason | **N/A** — none defined in profile/`AGENTS.md`; `/ground-spec` uses the manual `src/` + `tests/**` scan |
| Co-shipped live verify (P15) | FILE under `live_verify_dir` + pack under `fixtures_dir`; covers CAP/J | **path** — FILE-W1-37 `tests/verify/verify_access.py` (modify), FILE-W1-38 `seed_projects.json`, FILE-W1-39 `tests/_helpers/seed.py`; covers CAP-02 |
| Prior wave as-built row | `human_approved` (from prior `wave-acceptance`) | **W0 = human_approved** — `wave-accepted` applied to PR #12 tip `89e574d` 2026-12-29T10:31:47Z; recorded in as-built index row and Ground Report. Stale wording noted in O-4 |
| Prior Ground Report exists | `reports/Ground-Report-{SPEC}-W{N-1}.md` | **exists** — `Ground-Report-INIT-PROJCAT-001-W0.md` (outcome `pass`; GF-01 should-fix, GF-02/03/04 verify) |

**Gate verdict:** PASS — with carried risks O-1 (DEP-03 / S-1) and O-2 (D-1) below.

**Forge readiness:** none missing. W1 head exists locally; board seed complete. The W1 branch is not on `origin`; `commit_workspace` will publish it.

---

### Contracts consumed (from Ground-Report-W0 §Contracts produced)

Each contract was confirmed against `src/` (not spec text alone).

| Assumed contract | Entry point | Input shape | Output shape | Source | Confirmed? |
|-----------------|-------------|-------------|--------------|--------|------------|
| Authenticated edge | `AuthMiddleware` in `src/common/auth/auth_middleware.py`, mounted in `create_app()` (`src/app.py`) | `Authorization: Bearer <RS256 JWT>` with `exp` and non-empty `user_id` | sets `request.state.auth` to `AuthContext`; otherwise `401` envelope `UNAUTHORIZED` | Ground-Report-W0 | **yes** — `_verify` builds `AuthContext.model_validate({"user_id": …})`; `request.state.auth = context` |
| Auth context | `AuthContext` in `src/models/auth_models.py` | verified claims | `user_id` (min length 1); `tenant_id`, `role` optional, never populated | Ground-Report-W0 | **yes** |
| Error envelope | `BaseAppException` in `src/exceptions/base_exceptions.py` (`code`, `status_code`, `message`); `UnauthorizedError` exists | raised exception | `{error: {code, message}}` with the exception's status | Ground-Report-W0 | **yes** — W1 adds `DirectoryUnavailableError`, `AuditWriteError` as subclasses |
| Composition root / DI | `src/di/dependency_container.py` (not `container.py`, see L-02): `_INFRA_SERVICE_TYPES = (PostgresService,)`, `_BUSINESS_SERVICE_TYPES = ()`, `configure_container`, `provide_service`, `reset_container`; modules in `src/di/modules/` | optional extra modules | injector | Ground-Report-W0 | **yes** — W1 must append `DirectoryClientService` to the infra tuple and the new business services to the business tuple, plus bind them in `InfraModule` / `BusinessServicesModule` |
| Postgres session | `PostgresService.get_session_factory()` → `PostgresSessionFactory` (`src/infra_services/postgres_service.py`) | none | async context manager yielding one `AsyncSession`; commit on clean exit, rollback on error | Ground-Report-W0 | **yes** — one session spans business + audit writes (ADR-004) |
| Migrations | `postgres_migrations/env.py` (registers schema modules; has the "none yet in W0" marker), `scripts/create_postgres_migration.sh` | message argument | new revision in `postgres_migrations/versions/` (currently empty) | Ground-Report-W0 | **yes** — W1 must import each new schema module in `env.py` (FILE-W1-14) |
| Settings | `AppSettings.get_instance()` (`src/configs/app_settings.py`) | `APP_*` env vars | typed settings incl. `jwt_public_key_path`, `database_url` | Ground-Report-W0 | **yes** — directory endpoint/credentials settings do not exist yet; W1 adds them |
| Test harness | `tests/conftest.py` (`key_pair`, `other_key_pair`, `app_env`), `tests/_helpers/` (`tokens.py`, `config.py`, `http_client.py`), `tests/verify/verify_access.py`, `tests/config.yaml.example` | `tests/config.yaml` | PASS/FAIL lines, exit code | Ground-Report-W0 | **yes** — real-token acquisition is **not** present in `tokens.py` (D-1) |
| Layer contract | `.importlinter` `layer-architecture`: `src.api` > business_services > repository > schema | — | KEPT / BROKEN | Ground-Report-W0 | **yes** — TASK-W1-06 adds contracts a–c |

**Unconfirmed contracts:**
- **Directory / SSO (D-1, A-1, A-9):** token format as issued by the real SSO, per-request employment and admin-group lookup, batch lookup, and an exited test identity are all unverified. Ground-Report-W0 lists D-1 as "unverified — first task of W1". There is no directory client code in `src/` yet. TASK-W1-01 resolves this before TASK-W1-02 starts.
- **`user_id` claim name:** carried from L-03; confirm against a real token in TASK-W1-01.
- **Platform `AuthMiddleware` chassis:** W0 built it from `architecture.mdc` text, not from a platform reference (L-03). Not blocking for W1.

---

### Must read

- [x] `AGENTS.md`
- [x] MDC rules (domain-filtered; index `.cursor/rules/code-guidelines-index.mdc`):
  - [x] `architecture.mdc` — layers, `*_service` naming, routes call business services only
  - [x] `repository-pattern.mdc` — business → repository → ORM only; repositories return Pydantic models
  - [x] `database-migrations.mdc` — agent runs `create_postgres_migration.sh`; human runs `run_postgres_migration.sh`
  - [x] `infra-services.mdc` — `DirectoryClientService` belongs in `infra_services/`
  - [x] `dependency-injection.mdc` — `@inject`, `_INFRA/_BUSINESS_SERVICE_TYPES`, `reset_container()` in tests
  - [x] `fail-fast.mdc` — directory unreachable → typed error, no silent recovery
  - [x] `logging-loguru.mdc` — no directory payloads in logs; denial/directory ERROR logging
  - [x] `pydantic-schemas.mdc`, `strong-typing.mdc` — three tier models in `src/models`, no `dict`
  - [x] `http-api-conventions.mdc` — read routes (path id, query filters), `ETag` header
  - [x] `python-tooling.mdc`, `python-imports.mdc`, `testing-verify-flows.mdc` — `make check` and verify methodology
- [x] ADRs (keyword-matched, all Accepted):
  - [x] ADR-001 — tier projection is one business-service component (TASK-W1-06, -07)
  - [x] ADR-003 — directory read live per request, never synced; conditional on D-1 (TASK-W1-01, -02, -05)
  - [x] ADR-004 — audit rows commit in the business transaction; denial in its own transaction (TASK-W1-04, -07)
  - [x] ADR-005 — per-aggregate `version` column (TASK-W1-03 schema; `ETag` in TASK-W1-07)
  - ADR-002 (search) is W6 — not in scope
- [x] Spec: `docs/specification/product/INIT-PROJCAT-001.md` — REQ-06, 07, 08, 23, 33, 36, 37, 38; CAP-02; CTR-01; access matrix; A-1, A-9, Q-02
- [x] Plan wave section / §9 WorkManifest: `reports/Implementation-Plan-INIT-PROJCAT-001.md` W1 (lines 210–316; manifest W1)
- [x] Board wave issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/5 (EPIC https://github.com/tarento-sdd-poc-0538/projcat-api/issues/3) — projection only, not a second authority:
  - [ ] TASK-W1-01 — REQ-08, REQ-33 — depends_on: — — files: `as-built/Implementation-Status-INIT-PROJCAT-001.md`, `tests/config.yaml.example`, `tests/_helpers/tokens.py` — exit proof: review — PE reviews the D-1 section before TASK-W1-02 starts
  - [ ] TASK-W1-02 — REQ-07, REQ-08, REQ-33 — depends_on: TASK-W1-01 — files: `src/infra_services/directory_client_service.py`, `src/models/directory_models.py`, `src/exceptions/directory_exceptions.py`, `tests/unit/infra/test_directory_client_service.py`, `tests/unit/infra/test_directory_contract.py` — exit proof: `.venv/bin/pytest tests/unit/infra -q`
  - [ ] TASK-W1-03 — REQ-06, REQ-36 — depends_on: — — files: `src/database/postgres/schema/{project,membership}_schema.py`, `src/database/postgres/repository/{project,membership}_repository.py`, `src/models/project_models.py`, `postgres_migrations/env.py`, `tests/unit/database/test_project_repository.py` — exit proof: `.venv/bin/pytest tests/unit/database/test_project_repository.py -q`; revision created via the script
  - [ ] TASK-W1-04 — REQ-37, REQ-38 — depends_on: TASK-W1-03 — files: `audit_schema.py`, `audit_repository.py`, `denial_repository.py`, `src/models/audit_models.py`, `src/exceptions/audit_exceptions.py`, `tests/unit/database/test_audit_denial_repositories.py` — exit proof: `.venv/bin/pytest tests/unit/database/test_audit_denial_repositories.py -q`
  - [ ] TASK-W1-05 — REQ-06, REQ-07, REQ-08, REQ-33 — depends_on: TASK-W1-02, TASK-W1-03 — files: `src/business_services/entitlement_service.py`, `src/models/entitlement_models.py`, `tests/unit/business_services/test_entitlement_matrix.py` — exit proof: `.venv/bin/pytest tests/unit/business_services/test_entitlement_matrix.py -q`
  - [ ] TASK-W1-06 — REQ-06, REQ-23, REQ-33 — depends_on: TASK-W1-03 — files: `src/business_services/tier_projection_service.py`, `src/models/project_models.py` (modify), `.importlinter`, `tests/unit/business_services/test_tier_projection.py`, `tests/unit/api/test_route_projection_coverage.py` — exit proof: the two pytest files `&& make check`
  - [ ] TASK-W1-07 — REQ-06, REQ-07, REQ-08, REQ-38 — depends_on: TASK-W1-04, -05, -06 — files: `src/api/v1/project_read_routes.py`, `src/business_services/project_read_service.py`, `src/api/v1/__init__.py`, `tests/unit/api/test_project_read_routes.py` — exit proof: `.venv/bin/pytest tests/unit/api/test_project_read_routes.py -q`
  - [ ] TASK-W1-08 — REQ-37 — depends_on: TASK-W1-04, -05 — files: `src/api/v1/audit_routes.py`, `src/business_services/audit_read_service.py`, `tests/unit/api/test_audit_routes.py` — exit proof: `.venv/bin/pytest tests/unit/api/test_audit_routes.py -q` — **carries DEP-03 / S-1 (O-1)**
  - [ ] TASK-W1-09 — REQ-06, REQ-07, REQ-08, REQ-37 — depends_on: TASK-W1-07, -08 — files: `tests/verify/verify_access.py` (modify), `tests/fixtures/cap-02-access/seed_projects.json`, `tests/_helpers/seed.py` — exit proof: `.venv/bin/python -m tests.verify.verify_access` (human-run at `wave-acceptance`)
  - [ ] TASK-W1-10 — REQ-06 — depends_on: TASK-W1-09 — files: `as-built/Implementation-Status-INIT-PROJCAT-001.md`, `as-built/implementation-status.md` — exit proof: PE review of docs against W1 code

Note: `src/api/v1/` does not exist yet (W0 has only `src/api/health_routes.py`). TASK-W1-07 creates the package and its `__init__.py` ("modify" in the plan) and must register the routers in `create_app()`.

---

### Governance alignment

- [x] Slice spec does not contradict any listed ADR (ADR-001, -003, -004, -005 are all consistent with the W1 TASK notes; ADR-003 stays conditional on D-1)
- [x] Plan TASK MDC notes and ADR notes for this wave reviewed
- [x] Every initiative ADR cited for this wave is **Accepted** in `docs/specification/adr/`

---

### Observations (risks and carry-overs — none blocks the gate)

| ID | Observation | Action |
|----|-------------|--------|
| O-1 | **DEP-03 / S-1 open.** The merged spec's CTR-01 row names neither *audit read* nor *employee lookup* (`grep` finds neither in the CTR-01 row). TDD §3.6 added both; S-1 asked for a spec edit "before spec merge" and needs spec-owner/PM confirmation. The plan §10 states it is not blocking for coding-readiness, but TASK-W1-08 (audit read) depends on it (DEP-03, RISK-03). | Build TASK-W1-08 as planned. Before `wave-signoff`, get the spec owner/PM to confirm the S-1 edit (spec revision on a spec branch — not in this wave's code). Do not widen the operation beyond TDD §3.6 (admin-only; filters project, event type, actor, time range; paging; no edit/delete). |
| O-2 | **D-1 is unverified and needs the real SSO/directory.** TASK-W1-01 needs a reachable org SSO/directory test tenant, a real token, and an exited test identity. None exists in the repo; the agent cannot fabricate evidence. If a premise fails, TDD §9 fallbacks apply (batched singles and/or a token adapter in `infra_services/`). | Run TASK-W1-01 first. Human supplies tenant access and the exited identity. PE reviews the D-1 record before TASK-W1-02 starts. Stop and ask rather than guess the directory API. |
| O-3 | **Coverage false positive from W0 as-built text.** `workmanifest_contract.py --base-path .` reports `live_coverage_mismatch` on W2/W3/W4/W6/W7 because `Implementation-Status-INIT-PROJCAT-001.md` (listed in their `files[]`) contains the literal text `prayog:covers: CAP-02, REQ-08` in its Deferred table, and the scanner reads it as a self-declared marker. Not a W1 error. | In TASK-W1-10, reword that Deferred row without the literal marker (the as-built file is modified in W1 anyway). Re-run the validator with `--base-path .` at `/loop-spec` end. It will otherwise fail later waves' pre-implement. |
| O-4 | **GF-01 marker.** `tests/verify/verify_access.py` still has no `prayog:covers:` line. W1 modifies it. | In TASK-W1-09, add `prayog:covers: CAP-02, REQ-06, REQ-07, REQ-08, REQ-37` in the first ~20 lines (matches the W1 manifest). |
| O-5 | **As-built wording is stale.** Index row and detail say W0 is "awaiting `wave-signoff` merge", but PR #12 merged 2026-12-29T11:38:36Z (merge commit `a5bdf6a`); issue #4 is closed. `human_approved` is satisfied by `wave-accepted`. | Update the W0 wording when TASK-W1-10 overwrites the index row in place. |
| O-6 | **Carried W0 findings.** GF-02 (exited-employee denial, fail-closed on directory failure) and GF-03 (audit entries, immutability, admin-only read) are W1 scope. GF-04 (PE review of TASK-W0-05/07) was left to the human at W0 sign-off. | Cover GF-02/03 via TASK-W1-02/-05/-07 and -04/-08. GF-04 is a human item, not a W1 gate. |
| O-7 | **Postgres is needed for exit proof.** TASK-W1-03 and -04 exit criteria include Postgres integration/privilege cases, but `make test` uses a fake database via DI override (W0 convention). The migration must be generated with `create_postgres_migration.sh`, which needs a reachable `APP_DATABASE_URL`; applying it is **human-only** (`run_postgres_migration.sh head`). | Agent creates the revision and records its path in `Wave-Execution-INIT-PROJCAT-001-W1.md`; the human applies it before `wave-acceptance`. Mark Postgres-only cases clearly so `make test` stays green without a database, or use a DI fake where the plan says "fake session". |
| O-8 | **Tier-leak risk is highest-impact.** Plan stop condition: any Team/Commercial field in a Basic-only response → stop, do not continue to W2. Tier types must be absent-not-null. | Keep the TASK-W1-06 route-coverage and field-set tests merge-gating; do not weaken them to pass. |
| O-9 | **PM-1 / PM-2 defaults apply.** Real client name tier defaults to Team (PM-1); audit view is the API operation only (PM-2). | No action; do not build an audit screen. |

---

### Must update (in the same change as the code — via `/loop-spec`)

- [ ] Product spec — no edit in this wave's code PR. The S-1 CTR-01 edit (O-1) is a spec revision decided by the spec owner/PM
- [ ] `as-built/implementation-status.md` — overwrite the index row in place for W1 (TASK-W1-10); fix W0 wording (O-5)
- [ ] `as-built/Implementation-Status-INIT-PROJCAT-001.md` — D-1 record (TASK-W1-01), W1 behaviours, deferred table; remove the literal marker text (O-3)
- [ ] `tests/README.md` — feature map rows (tier projection, entitlement, audit, directory contract), identity classes table (real SSO token, member, admin, exited), `tests/config.yaml.example` keys. **Do not** put coverage ids here (coverage lives in the verify script marker)
- [ ] Unit verification scope — entitlement matrix (one case per spec access-matrix row), tier field sets, route coverage, no-admin-grant-route, fail-closed directory, audit rollback, denial-write failure
- [ ] Live verification — extend `tests/verify/verify_access.py` plus `seed_projects.json` and `tests/_helpers/seed.py` (CAP-02; `SMOKE-` prefix; teardown); human-run + look-ats at `wave-acceptance`
- [ ] ADR — none expected. If D-1 fails in a way that changes ADR-003, stop and raise it for PE review before coding around it

---

### Must not

- [ ] Implement against spec wording that contradicts an Accepted ADR without first superseding that ADR
- [ ] Duplicate unit verification assertions in live smoke scripts
- [ ] Assume a contract from a prior wave without the Ground Report (or flagging it as unconfirmed above)
- [ ] Cache directory state across requests (ADR-003); the memo is request-scoped only
- [ ] Return ORM objects from repositories, or let `src.api` import a full-detail model
- [ ] Add any route that grants or removes admin rights (REQ-33), or edits/deletes audit entries
- [ ] Log directory payloads (logging rule) or invent directory API details before TASK-W1-01 records them
- [ ] Apply a migration (human-only), or hand-write a revision instead of using the create script
- [ ] Open a branch, commit, push, open a PR, apply labels, or create board issues from this skill

---

### Verification plan

| Layer | What it proves | Command (from tests_readme / profile) |
|-------|----------------|---------------------------------------|
| Static check | black, ruff, pyright strict, import-linter layers (incl. new contracts a–c) | `make check` |
| Unit | Entitlement matrix, tier projection, route coverage, directory fail-closed and memo, audit rollback, denial logging (no external I/O) | `make test` |
| Integration/contract | Repositories and audit privilege test on Postgres; directory contract against the recorded fake and once against the real directory (D-1) | per TASK exit proof; human-supplied Postgres / directory tenant |
| Live verify | CAP-02 tier probes on record and list, member vs non-member, exited identity, admin audit read — on real infra (human-run at `wave-acceptance`) | `.venv/bin/python -m tests.verify.verify_access` + `seed_projects.json`, `identities.example.json`; look-at: audit table rows |
| Ground check | Assigned wave REQs satisfied; boundaries respected | N/A — no `ground_command` defined; manual `src/` + `tests/**` scan |

> Agent implements the verify script in `/loop-spec`; it does **not** run it as success evidence.

### Human wave-acceptance (after loop-spec + Draft PR)

- [ ] Apply the generated migration (`./scripts/run_postgres_migration.sh head`) and bring up API + Postgres + directory tenant
- [ ] Run `.venv/bin/python -m tests.verify.verify_access` (needs Basic-only, member, admin and exited identities)
- [ ] Inspect audit table rows for the seeded audited change (actor, time, event type, project)
- [ ] Stop condition: any Team/Commercial field in a Basic-only response → reject, do not proceed to W2
- [ ] Signal accept with GitHub label `wave-accepted` on the tip (content skills never apply it)
- [ ] Apply tip hygiene for any hotfixes before Pass-2 closeout

---

### Tracker / PR (read-only context)

- Initiative: INIT-PROJCAT-001
- Issue: #5 (EPIC #3)
- Spec path: `docs/specification/product/INIT-PROJCAT-001.md`
- Verify command (human): `.venv/bin/python -m tests.verify.verify_access`
- ADRs in scope: ADR-001, ADR-003, ADR-004, ADR-005
- Wave head: bound by Forge/human context — `feature/INIT-PROJCAT-001-w1-identity-tiering-audit`

---

### Checklist publish readiness (on `pass` — fill handoff.forge commit_workspace)

| Field | Value |
|-------|-------|
| Workflow outcome | `pass` — gate verdict PASS, WorkManifest clean for W1, commands resolved, board seeded, W0 `human_approved` |
| Next | `loop-spec` (`skill`) — `external_action: false` |
| Forge (this hop) | `commit_workspace` **required** — publish `Pre-Implement-INIT-PROJCAT-001-W1.md` to `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` |
| Later | After `/loop-spec`, `wave-pr-action` opens the Draft PR (checklist + code already on tip) |

Recommend `/commit-workspace` after explicit authorization. Do not open the PR here.

---

### Merge order (if cross-module / cross-service)

N/A — single repository. W2 depends on W1 (`EntitlementService`, `TierProjectionService`, project/audit repositories). projcat-web consumes CTR-01 later; see O-1.

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: pre-implement
  outcome: pass
  artifact:
    path: docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W1.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W1
    board_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/5
    epic_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/3
    tasks:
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
    commands:
      check_command: make check
      test_command: make test
      verify_command: .venv/bin/python -m tests.verify.verify_access
      ground_command: N/A
    live_verification:
      applicable: true
      covers: [CAP-02, REQ-06, REQ-07, REQ-08, REQ-37]
      fixtures:
        - tests/fixtures/cap-02-access/seed_projects.json
        - tests/fixtures/cap-02-access/identities.example.json
      human_observations:
        - "Audit table rows for the seeded audited change carry actor, time, event type, project"
    workmanifest_contract: pass
    spec_pr_merge_commit: 440d45988b2d0101e4a54c56b93f19558e1a1a6c
    prior_wave:
      wave: W0
      human_approved: true
      pr: https://github.com/tarento-sdd-poc-0538/projcat-api/pull/12
      merge_commit: a5bdf6a84a881ab53a481a989e1ad1eb7e9c9bd4
    observations: [O-1, O-2, O-3, O-4, O-5, O-6, O-7, O-8, O-9]
    unconfirmed_contracts: [directory-sso-d1, user-id-claim-name, platform-auth-middleware-chassis]
  next_candidates:
    - loop-spec
  human_checkpoint: false
  external_action: false
  forge:
    action: commit_workspace
    head_ref: feature/INIT-PROJCAT-001-w1-identity-tiering-audit
    paths:
      - docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W1.md
    message: "docs(spec): add INIT-PROJCAT-001 W1 pre-implement checklist"
```
