# Ground report — INIT-PROJCAT-001 W1

| Field | Value |
|-------|-------|
| Wave | W1 — Identity, entitlement, tier projection and audit foundation |
| Spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Initiative | INIT-PROJCAT-001 |
| Date | 2026-12-30 |
| Wave head (exact) | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` @ `30810b49914d9a1050e018af02c35bbaf5bb8161` — reviewed head for sign-off |
| PR URL (if any) | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/13 (Draft, base `develop`) — read-only context |
| Status | Draft |
| Review deadline | 2027-01-01 |
| Deciders | Tech lead / reviewer: PE — explicit LGTM required |
| Outcome | pass |
| Outcome reason | All eight assigned REQs have verified artifacts for their W1 scope, G1–G10 hold, no Blocking `GF-*` is open, and S-1 / DEP-03 is recorded as waived by the spec owner/PM. Four `GF-*` remain open as Verify. |
| Assigned REQs | REQ-06, REQ-07, REQ-08, REQ-23, REQ-33, REQ-36, REQ-37, REQ-38 (plan §9 TASK `implements` for W1; CAP-02 live rung) |

## Evidence sources (separate layers)

| Layer | Source | Summary |
|-------|--------|---------|
| Unit | `make test`, re-run for this report (and again on the second pass) | 121 passed, 6 skipped in 1.65s. It matches `Wave-Execution-INIT-PROJCAT-001-W1.md`. The six skips are the Postgres-only cases (need `PROJCAT_TEST_DATABASE_URL`). The wave report records 127 passed, 0 skipped against a scratch Postgres; that run was not repeated here. |
| Static | `make check`, re-run for this report | Exit 0. import-linter reported `Contracts: 4 kept, 0 broken` (layers; routes never import persistence; business services never import ORM schema; only the entitlement service talks to the directory client). |
| Ground | `{ground_command}` is not defined (profile has none). Manual scan of `src/` and `tests/**` | Entry points, routes and models below were read in source and matched to the unit tests. |
| Accept | Label `wave-accepted` on PR #13 tip `30810b4`, applied by `devendra-tarento` at 2026-12-30T06:01:44Z | Human wave-acceptance for CAP-02 / `tests.verify.verify_access`. The script's output is not in the repo, so the label is the only record of the live run. |

## Automated ground check output

`{ground_command}` is not defined in the harness profile, so there is no automated output. Manual REQ validation (G2) is in the checklist below.

## REQ checklist (wave-assigned only)

| REQ | Spec claim | Verified artifact | CAP/J covers | Look-ats | Status |
|-----|-----------|-------------------|--------------|----------|--------|
| REQ-06 | Each viewer receives exactly the fields of the highest tier they are entitled to, and of every lower tier, and no field of a higher tier. | `TierProjectionService.project` / `project_many` (`src/business_services/tier_projection_service.py`) is the only builder of `BasicProject` ⊂ `TeamProject` ⊂ `CommercialProject` (`src/models/project_models.py`). Routes `GET /api/v1/projects/{project_id}` and `GET /api/v1/projects` (`src/api/v1/project_read_routes.py`). Unit proof: `test_tier_projection.py`, `test_route_projection_coverage.py`, `test_project_read_routes.py`, `test_entitlement_matrix.py`. Live: `tests/verify/verify_access.py`. | CAP-02 | N/A (scriptable) | pass for W1 scope. Only read surfaces exist; W7 adds search and coverage views. |
| REQ-07 | Entitlement is evaluated per project on every read. | `EntitlementService.tier_for` (`src/business_services/entitlement_service.py`) with a request-scoped directory memo (`DirectoryRequestScope`); no cross-request memo. Proof: `test_entitlement_matrix.py` (one case per access-matrix row; membership change applies on the next call), `test_project_read_routes.py`. | CAP-02 | N/A | pass |
| REQ-08 | Only current employees can use the catalogue. | W0 `AuthMiddleware` plus `EntitlementService.resolve_caller`, which turns an exited or unknown caller into a 401 `UNAUTHORIZED` with no repository call and a denial entry. Directory failure → 503 `DIRECTORY_UNAVAILABLE`, no data (fail closed). Proof: `test_entitlement_matrix.py`, `test_project_read_routes.py`, `test_directory_client_service.py`. Closes the W0 partials (W0 GF-02). | CAP-02 | N/A | pass against the **stand-in** directory only (see GF-02). |
| REQ-23 | Viewers at Basic tier see only the descriptor of a confidential project, never the client name. | `BasicProject` carries the descriptor when the confidential flag is set; the real client name appears from Team up (PM-1 default). Proof: `test_tier_projection.py`. | N/A | N/A | pass for W1 scope. W3 and W6 extend it. |
| REQ-33 | Admin rights follow membership of the admin SSO group; there is no in-app grant or removal. | The admin flag is read from the directory row on each request. `test_route_projection_coverage.py` fails if any route grants or removes admin rights. Proof also in `test_entitlement_matrix.py`. | N/A | N/A | pass against the **stand-in** directory only (see GF-02). |
| REQ-36 | A concurrent edit never silently overwrites another edit. | W1 scope only: `projects.version` column (`src/database/postgres/schema/project_schema.py`), carried into the `ETag` header of the record read. Proof: `test_project_repository.py`, `test_project_read_routes.py`. | N/A | N/A | pass for W1 scope. Conflict detection on writes is W3/W7. |
| REQ-37 | Every audited event is recorded durably with who, when and what. | `AuditRepository.append(session, draft)` (`src/database/postgres/repository/audit_repository.py`) writes in the caller's session and raises `AuditWriteError` on failure. Append-only table (trigger rejects UPDATE/DELETE/TRUNCATE for every role). `GET /api/v1/audit-entries` is admin-only with filters (project, event type, actor, time range) and paging; the audit path exposes only GET. Proof: `test_audit_denial_repositories.py`, `test_audit_routes.py`. Revision `postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py`. | CAP-02 | `Audit table → rows for the seeded audited change` carry actor, time, event type, project (human look-at; ack = `wave-accepted`) | pass for W1 scope. The business events are emitted by W3+ writes. The Postgres-only cases skip in `make test` (see GF-04). |
| REQ-38 | Denied attempts to reach Team or Commercial content are logged for review. | `DenialRepository.record` runs in its own transaction after the decision. A failed write logs ERROR and leaves the response unchanged. Written for an exited or unknown caller, an above-tier record read and a non-admin audit read. Proof: `test_audit_denial_repositories.py`, `test_project_read_routes.py`, `test_audit_routes.py`. | N/A | N/A | pass for W1 scope. Unauthenticated denials at the edge are not logged (see GF-03). |

## Boundary checks

| Rule | Source | Status |
|------|--------|--------|
| Tier is computed in one place; every project-returning route goes through the projection; `src.api` never imports `ProjectDetail` / `MemberDetail` | ADR-001 | pass — `test_route_projection_coverage.py` (route enumeration flattens included routers and cross-checks OpenAPI paths) |
| Directory state is read per request, never from the token, fail closed | ADR-003 | pass for the stand-in. ADR-003 stays conditional on D-1 (GF-02) |
| Audit write shares the business transaction; denial is written in its own transaction | ADR-004 | pass — `AuditRepository.append(session, …)` and `DenialRepository.record` |
| `version` column on the project row | ADR-005 | pass — column present, `ETag` = version; conflict handling is later |
| Routes call business services only; routes never import persistence | `architecture.mdc` | pass — import-linter contract KEPT |
| Business services never import ORM schema; repositories return Pydantic models, not ORM objects | `repository-pattern.mdc` | pass — import-linter contract KEPT; asserted in `test_project_repository.py` |
| Only the entitlement service imports the directory client | ADR-003 | pass — import-linter contract KEPT (1 ignored import) |
| Fail fast on an unreadable directory file at startup | `fail-fast.mdc` | pass — `test_directory_client_service.py` |
| No directory payload in logs | `logging-loguru.mdc` | pass — covered by the unreachable and malformed cases |
| Migrations: create script only, agent never applies | `database-migrations.mdc` | pass — one revision produced by `create_postgres_migration.sh`; not applied by the agent |
| Single-tenant: only `user_id` consumed | TDD §3.7 (FF-06) | pass — unchanged from W0 |

## Cross-spec contracts consumed

| Assumed contract | Source | Match? |
|-----------------|--------|--------|
| `AuthMiddleware` sets `request.state.auth` (`AuthContext.user_id`); deny by default; only `/health` public | Ground-Report-W0 §Contracts produced | yes — the W1 routes read `user_id` from it; `test_auth_middleware.py` unchanged |
| Error envelope via `BaseAppException` subclasses | Ground-Report-W0 | yes — W1 adds `ForbiddenError` (403), `NotFoundError` (404), `DirectoryUnavailableError` (503), `AuditWriteError` |
| DI composition root and `_INFRA_SERVICE_TYPES` tuple | Ground-Report-W0 | yes — the directory client was added to the tuple |
| `PostgresService.get_session_factory()` yields one transactional session | Ground-Report-W0 | yes — used by the audit and denial repositories |
| Migrations: create script only, no revision existed | Ground-Report-W0 | yes — the first revision now exists, not applied by the agent |
| `tests/verify/verify_access.py`, `make check`, `make test` | Ground-Report-W0 | yes — the script was extended; W0 GF-01 (missing `prayog:covers` marker) is now closed: line 1 reads `# prayog:covers: CAP-02, REQ-06, REQ-07, REQ-08, REQ-37` |
| D-1: SSO issues RS256 JWTs verifiable with a static key | W0 GF-02 / TDD §9 | **not verified** — deferred by POC decision (GF-02) |

## Discrepancies (must fix before human checkpoint)

| ID | REQ | Finding | Severity |
|----|-----|---------|---------|
| GF-01 | REQ-37 | **S-1 / DEP-03 — WAIVED (not open).** The merged spec's CTR-01 row names neither *audit read* nor *employee lookup* (`GET /api/v1/audit-entries` is built from TDD §3.6 under TASK-W1-08). The spec owner/PM waived the S-1 precondition; it is recorded as a comment on PR #13 on 2026-12-30 (comment author `devs4522`, 2026-12-30T06:12:46Z): "S-1 confirmed: CTR-01 includes audit read and employee lookup, derived from REQ-37 and REQ-10/13/14/30; spec text amendment deferred to the spec lane." Waiver recorded at the user's instruction; it does not block `wave-signoff`. The CTR-01 text itself is still unamended; that edit belongs to the spec lane, not this wave. | Waived |
| GF-02 | REQ-08, REQ-33 | D-1 is **deferred by POC decision** and a config-backed stand-in is adopted (`DirectoryClientService` reading `APP_DIRECTORY_USERS_PATH`; locally signed RS256 tokens). The real SSO/directory was never contacted, so REQ-08 and REQ-33 are proven against the stand-in only, and the `user_id` claim name is unconfirmed (W0 GF-02/L-03 carried). PE signed off the D-1 record: review on PR #13 by `devendra-tarento`, 2026-12-30T06:01:30Z, "Reviewed and Signed off D-1". ADR-003 stays conditional on D-1. `test_directory_contract.py` is the swap check for a real client. | Verify |
| GF-03 | REQ-38 | A denial at the edge (missing, invalid or expired token) is not logged: the W0 middleware has no database hook and the file was out of W1 scope. REQ-38 names attempts to reach Team or Commercial content, which an unauthenticated caller never reaches, so this is a coverage gap rather than a data leak. Exited callers *are* logged. | Verify |
| GF-04 | REQ-37, REQ-38 | The live `verify_access` output is not stored in the repo (the label is the only record, as in W0). The migration apply was a human step before acceptance; nothing in the repo confirms it happened. The Postgres-only cases (append-only trigger rejecting UPDATE/DELETE/TRUNCATE, repository round trip) skip in `make test` and ran only on the developer's scratch Postgres. The privilege REVOKEs for the app role are a deploy-time step. | Verify |
| GF-05 | REQ-06 | TASK-W1-10 (as-built docs) has no recorded PE review; the PR review covers D-1 only (L-08). W0 GF-04 (PE review of TASK-W0-05/07) is likewise not visible. (The earlier finding that `Learning-Extract-INIT-PROJCAT-001-W1.md` was missing is resolved: the file now exists and is cited below.) | Verify |

None is Blocking.

## Learning cited

Source: `Learning-Extract-INIT-PROJCAT-001-W1.md` (human_fix_detected: no). Cited only; the learning is not re-authored here. W0 learning L-01 to L-04 still applies as in Ground-Report-W0.

| L-id | Class | How it affects this ground |
|------|-------|----------------------------|
| L-01 | SPEC | The S-1 / DEP-03 precondition was never met before spec merge; this is the background to GF-01 (waived). |
| L-02 | SPEC | D-1 deferred with a stand-in; REQ-08 and REQ-33 are proven against the stand-in only (GF-02). |
| L-03 | SPEC | The plan promises denial entries for unauthenticated access, but the edge has no database hook (GF-03). |
| L-04 | SPEC | One migration revision covers all four W1 tables; W2 must create its revision from a migrated database (see the Core schema contract). |
| L-05 | HARNESS | Six Postgres-only cases skip in `make test`; the append-only trigger proof depends on a scratch Postgres run (GF-04). |
| L-06 | HARNESS | The route-coverage guard first passed vacuously; the final version asserts it found the routes. This supports the ADR-001 boundary check. |
| L-07 | HARNESS | The live `verify_access` output is not retained; the label is the only record (GF-04). |
| L-08 | SKILL | The PE review that gates TASK-W1-02 came after it started; the TASK-W1-10 review is not recorded (GF-05). |

## Contracts produced by this wave

| Contract | Module / component | Entry point | Input shape | Output shape | Invariants | Next wave |
|----------|--------------------|-------------|-------------|--------------|------------|-----------|
| Directory client | `src/infra_services/directory_client_service.py`, `src/models/directory_models.py`, `src/exceptions/directory_exceptions.py` | `DirectoryClientService.open_request_scope()` returning a `DirectoryRequestScope` with `resolve_caller(user_id)` and `resolve_many(user_ids)` | user id(s) | `DirectoryUser` (employed, admin flag, leadership flag) or none for an unknown id; a map for `resolve_many` | The memo lives only inside one request scope; a new request calls the source again. An unreachable or malformed source raises `DirectoryUnavailableError` (503 `DIRECTORY_UNAVAILABLE`), logged at ERROR without payload. Startup fails if the file is unreadable. The stand-in source can be swapped for a real client without changing callers (`test_directory_contract.py`). | W2+ |
| Entitlement | `src/business_services/entitlement_service.py`, `src/models/entitlement_models.py` | `EntitlementService.open_directory_scope()`, `resolve_caller(scope, user_id)` returning a `CallerState`, `tier_for(...)` | caller state, project detail, membership | `TierType`: Basic, Team or Commercial | Evaluated per project on every request. Exited or unknown callers never reach `tier_for`. Leadership → Commercial; owner/custodian → Commercial (an admin owner without leadership stays at Team until approval, which arrives in W5); admin → Team; active member (active project) or final-team member (closed project) → Team; else Basic. | W2+ |
| Tier projection | `src/business_services/tier_projection_service.py`, `src/models/project_models.py` | `TierProjectionService.project(detail, tier)`, `project_many(...)` | `ProjectDetail` (full detail) and a `TierType` | `BasicProject`, `TeamProject` or `CommercialProject` | The only constructor of tier models. Higher-tier fields are absent, not null. A confidential project shows the descriptor at Basic; the real client name appears at Team. Every new project-returning route must be classified in `test_route_projection_coverage.py` or the test fails. New fields are added per tier there. | W2+ |
| Project read API | `src/api/v1/project_read_routes.py`, `src/business_services/project_read_service.py`, `src/api/v1/__init__.py` | `GET /api/v1/projects/{project_id}`; `GET /api/v1/projects?limit&offset`; `ProjectReadService.read_project`, `list_projects`; `api_router` mounted in `create_app()` | bearer token; path id; paging | the caller's tier model plus `ETag` = project `version`; a page of rows each at its own tier | Exited → 401 with no repository call; directory failure → 503 with no data; unknown project → 404; list reads write no denial rows; a record read asks for the whole record, so a denial is written when the tier is below Commercial. | W2+ |
| Audit append and read | `src/database/postgres/repository/audit_repository.py`, `src/models/audit_models.py`, `src/exceptions/audit_exceptions.py`, `src/business_services/audit_read_service.py`, `src/api/v1/audit_routes.py` | `AuditRepository.append(session, AuditEntryDraft)`, `list_entries(session, AuditQuery)`; `GET /api/v1/audit-entries` | draft with actor, event type, project, snapshot; query with project, event type, actor, time range, paging | `AuditEntry`; `AuditPage` newest first | The append runs in the caller's session, so it commits or rolls back with the business write (ADR-004); failure raises `AuditWriteError`. The table is append-only (trigger, every role). The read is admin-only and GET-only; non-admin gets 403 and a denial entry. `AuditEventType` is the vocabulary W3+ writes must use. Operation named in CTR-01 per the GF-01 waiver. | W2+ |
| Denial log | `src/database/postgres/repository/denial_repository.py` | `DenialRepository.record(...)` | caller, project, requested tier, reason (`DenialReasonType`) | stored `DenialEntry`; returns False when the write fails | Own transaction, after the decision. A failure logs ERROR and never changes the response. | W2+ |
| Core schema and repositories | `src/database/postgres/schema/{project,membership,audit}_schema.py`, `src/database/postgres/repository/{project,membership}_repository.py`, `postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py` | `ProjectRepository`, `MembershipRepository`; revision `d6bd048e4fb2` | sessions and Pydantic models | `ProjectDetail`, `MemberDetail` | Repositories return Pydantic models, never ORM objects. `projects.version` starts at 1. One revision covers `projects`, `project_memberships`, `audit_log`, `denial_log`. Applying is human-owned; the create script refuses a second revision while the database is not at head, so W2 must be created from a migrated database. | W2 |
| Error codes and exceptions | `src/exceptions/base_exceptions.py` | `ForbiddenError` (403), `NotFoundError` (404) | message | error envelope | Same envelope shape as W0. | W2+ |
| Test harness additions | `tests/_helpers/{tokens,seed,config,api_paths}.py`, `tests/fixtures/cap-02-access/`, `tests/verify/verify_access.py` | `build_signed_token`; seed helper; `.venv/bin/python -m tests.verify.verify_access`; env `APP_DIRECTORY_USERS_PATH`, optional `PROJCAT_TEST_DATABASE_URL` | `tests/config.yaml` with `auth`, `seed`, `fixtures.seed_pack_path` | PASS lines; exit codes | The verify script keeps line 1 `# prayog:covers: CAP-02, …`; W2 extends it rather than adding a second covering file. The seeded audit row is append-only and stays after teardown (`SMOKE-` subject). | W2+ |

## Exact-head merge package (for wave-signoff)

- PR URL / wave head: https://github.com/tarento-sdd-poc-0538/projcat-api/pull/13 @ `30810b49914d9a1050e018af02c35bbaf5bb8161` — **expected reviewed head SHA**
- Ground Report path: `docs/specification/reports/Ground-Report-INIT-PROJCAT-001-W1.md`
- Accept evidence: `wave-accepted` on tip (wave-acceptance) — human approved already
- Wave-Execution path: `docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md`
- Learning-Extract path: `docs/specification/reports/Learning-Extract-INIT-PROJCAT-001-W1.md`
- As-built: W1 `human_approved` from wave-acceptance (not re-marked here). The status text in `Implementation-Status-INIT-PROJCAT-001.md` and the index row was updated locally to say the wave is accepted.
- Required merge fields (human fills at `wave-signoff`): `reviewed_head_sha`, `merge_commit_sha`
- Head note: this report and the as-built edits are uncommitted local changes. If `commit_workspace` pushes them, the PR head SHA moves. Re-confirm the reviewed head SHA at `wave-signoff`.

### Human merge checklist (wave-signoff)

- [ ] Review REQ checklist — all eight REQs pass for W1 scope; GF-02 and GF-03 are known limits, not failures
- [ ] Review §Contracts produced — accurate and complete for W2
- [ ] Confirm GF-01 (S-1 / DEP-03) is waived by the spec owner/PM per the PR #13 comment of 2026-12-30
- [ ] Confirm reviewed head SHA matches the package above
- [ ] Confirm human_approved already recorded at wave-acceptance (do not re-mark)
- [ ] Merge the wave PR manually at wave-signoff (human only) — record merge commit SHA
- [ ] Do not ask Gateflow/Forge to merge; no approval-label auto-merge

## Ready for wave-signoff (merge)?

yes — no Blocking `GF-*`. S-1 / DEP-03 is waived (GF-01), not open. GF-02 to GF-05 are Verify items for the human at sign-off: confirm the migration was applied, and note that the PE review of TASK-W1-10 is not recorded.

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: ground-spec
  outcome: pass
  artifact:
    path: docs/specification/reports/Ground-Report-INIT-PROJCAT-001-W1.md
  blockers: []
  signals:
    wave: W1
    contracts_produced: 8
    assigned_reqs: [REQ-06, REQ-07, REQ-08, REQ-23, REQ-33, REQ-36, REQ-37, REQ-38]
    waived:
      - {id: GF-01, ref: "S-1 / DEP-03", by: "spec owner/PM", record: "PR #13 comment 2026-12-30"}
    open_findings:
      - {id: GF-02, severity: verify}
      - {id: GF-03, severity: verify}
      - {id: GF-04, severity: verify}
      - {id: GF-05, severity: verify}
    learning_cited: [L-01, L-02, L-03, L-04, L-05, L-06, L-07, L-08]
  next_candidates:
    - wave-done-action
  human_checkpoint: false
  external_action: true
  forge:
    action: update_board_status
    ticket: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/5
    status: done
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w1-identity-tiering-audit
      message: "docs(W1): ground report and as-built for INIT-PROJCAT-001"
```
