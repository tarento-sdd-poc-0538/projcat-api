# Technical Design Document — INIT-PROJCAT-001

| Field | Value |
|-------|-------|
| Initiative | INIT-PROJCAT-001 |
| Spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| Feasibility report | `docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md` |
| PRD digest | `sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789` (H1; recomputed from `projcat-meta/prd/INIT-PROJCAT-001.md`: match) |
| Impact map / revision | `projcat-meta/prd/reports/Impact-Map-INIT-PROJCAT-001.md` / `3` |
| Repo scope digest | `sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2` (H2, carried from spec; map revision unchanged) |
| Approved meta PR head | `a614c99907068c4ec2c8df6735ebf67ee99fbbc7` (G1) |
| Source freshness | CURRENT — H1 recomputed and matches; map revision 3; meta `develop` has no `prd/` change after `6bbada1`; spec file unchanged since the feasibility run |
| Repo | tarento-sdd-poc-0538/projcat-api |
| Date | 2026-12-17 |
| Branch | `chore/INIT-PROJCAT-001-spec-projcat-api` (spec PR #2, Draft, `spec-pending` — TDD published via Forge) |
| Initiative segment | `INIT-PROJCAT-001` |
| Status | Draft |
| Review deadline | 2026-12-24 |
| Deciders | PE: `tarento-sdd-poc-0538/pe-team` — explicit LGTM required, not approval by silence |

---

## 1. Problem statement

The service is greenfield; the technology choices are already fixed by the MDC rule set (layering, persistence, migrations, DI and logging conventions). Five cross-cutting mechanisms are unspecified and could be built incompatibly: the single point that shapes response field sets (REQ-06, REQ-23, FF-01); the way search composes with it (REQ-16, FF-02); the integration style for employment and group state held by the directory (REQ-07, REQ-08, REQ-34, FF-03); the storage path and transaction scope of audit and denial entries (REQ-37, REQ-38, FF-04); and the concurrency token exposed through CTR-01 (REQ-36, FF-05). Two further gaps — token-verification fit with the platform middleware (FF-06) and CTR-01 operation coverage (FF-07) — are resolved here without ADRs.

---

## 2. Module / package boundaries

**Grounding (NON-NEGOTIABLE 11):** `src/` and `tests/` do not exist (`ls src tests` → no such directory); codegraph unavailable; no ADRs existed before this review. Every module below is **new**; no existing module is relevant. Layer rules are taken from `architecture.mdc`, `repository-pattern.mdc`, `infra-services.mdc`, `http-api-conventions.mdc`.

| Module | Current state | Change | Owns |
|--------|---------------|--------|------|
| `src/api/v1/*_routes.py` | new | create | HTTP edge: parsing, `If-Match` / `ETag`, error-envelope mapping; calls business services only |
| `src/common/auth/` | new | create | Verification of the bearer token; produces `AuthContext` (`user_id` only consumed) |
| `src/business_services/tier_projection_service.py` | new | create | The only constructor of tier response models (ADR-001) |
| `src/business_services/entitlement_service.py` | new | create | Per-project tier resolution from membership, ownership, leadership, admin flag, approval state |
| `src/business_services/*_service.py` (project, membership, handover, search, coverage, value-list, access-request, audit-read) | new | create | Use cases, transaction boundaries, audit calls |
| `src/infra_services/directory_client_service.py` | new | create | Outbound directory client (ADR-003) |
| `src/infra_services/postgres_service.py` | new | create | Pool / session factory (`PostgresSessionFactory` protocol) |
| `src/database/postgres/repository/` | new | create | Queries, ORM↔Pydantic mapping, compare-and-set update (ADR-005), search queries (ADR-002), audit/denial inserts (ADR-004) |
| `src/database/postgres/schema/` | new | create | ORM tables; only repositories import it |
| `src/models/*_models.py` | new | create | All Pydantic DTOs including the three tier response types |
| `src/exceptions/` | new | create | Typed errors incl. `ConflictError`, `DirectoryUnavailableError`, `AuditWriteError` |

**Boundary diagram (text):**

```
projcat-web → [api/v1 routes + AuthMiddleware] → [business_services]
                                                   ├→ [EntitlementService] → [repositories] → Postgres
                                                   ├→ [TierProjectionService]  (sole builder of Basic/Team/Commercial types)
                                                   ├→ [DirectoryClientService] → org SSO/directory
                                                   └→ [repositories: records, search, audit, denial] → Postgres
```

Import-linter contracts (in addition to the two in `repository-pattern.mdc`): (a) `src.api` may not import full-detail record models; (b) only `tier_projection_service` may import the three tier response model constructors' builder helpers; (c) `src.business_services` may not import `src.infra_services.directory_client_service` except the identity/entitlement services.

---

## 3. Public interface contracts

Shapes in engineering terms; Pydantic models live in `src/models/`.

### 3.1 `api/v1` → business services

**Entry point:** one method per CTR-01 logical operation (§3.6). **Arguments:** `AuthContext` (verified `user_id`), path ids, JSON body model for writes, query model for GET filters, `expected_version` taken from `If-Match` for conflict-checked writes. **Return:** a tier response model or a list of them with paging; for writes the new `version`. **Errors:** typed `BaseAppException` subclasses mapped to the error envelope (§6). **Invariants:** routes never build tier models, never touch repositories.

### 3.2 `EntitlementService` → repositories / `DirectoryClientService`

**Entry points:** `resolve_caller(user_id) → CallerState` (employed, is_admin, is_leadership; fails with `DirectoryUnavailableError`); `tier_for(caller, project_ids) → map[project_id → Tier]`. **Invariants:** evaluated on every request, memoised only within the request; an exited or unknown caller never reaches `tier_for`; the admin-without-leadership owner/custodian approval state is an input, not a cache.

### 3.3 `TierProjectionService`

**Entry point:** `project(detail: ProjectDetail, tier: Tier) → BasicProject | TeamProject | CommercialProject` (and a list variant). **Invariants:** output type is exactly the type for `tier`; higher-tier fields are structurally absent (distinct types, not optional fields); masked-client descriptor substitution happens here and only here; the same call is used by single read, list and search hits (ADR-001).

### 3.4 `SearchService` → search repository

**Entry point:** `search(caller, text, filters, page) → SearchPage{hits, total, facets, empty_reason}`. **Invariants:** the repository receives a per-row tier mapping and matches against the tier-appropriate search column only; `total`, `facets` and `empty_reason` are aggregates over the entitled row set; hits are handed to `TierProjectionService` before leaving the service (ADR-002).

### 3.5 Business services → audit / denial / conflict-checked writes

**Entry points:** `AuditRepository.append(session, entry)`; `DenialRepository.record(entry)` (own transaction); `ProjectRepository.update_if_version(session, project_id, expected_version, change) → new_version | raises ConflictError`. **Invariants:** the audit append takes the caller's session so one `commit` covers both; failure to append aborts the business transaction; denial recording never alters the response (ADR-004, ADR-005).

### 3.6 CTR-01 logical operations (resolves FF-07)

Transport details (paths, verbs) are fixed at plan time under `http-api-conventions.mdc`. The operation set is:

| Group | Operations |
|-------|-----------|
| Records | read, list, create, edit, back-fill, change planned end date, links (add/edit/remove) |
| Team | add member, roll off, final-team add/remove, handover submit/edit, close, hand over ownership, reassign ownership, assign custodian, complete handover on behalf |
| Search | search with filters |
| Value lists | list values, add/rename/retire/merge, request value, decide request, read request status |
| Access | list/approve/deny/re-raise Commercial-access requests; grant/revoke leadership |
| Coverage | coverage view: inputs = period start/end; outputs = measure (a), measure (b), pending list, overdue list, exited-owner list, exited-active-member list |
| **Added by this review** | **employee lookup**: input = name fragment, output = employee id and display name only, current employees only (needed so a caller can name a successor, member or custodian); **audit read** (admin only): input = optional project, event type, actor, time range, paging; output = audit entries |

Both added operations are inferred from existing REQs (REQ-10, REQ-13, REQ-14, REQ-30 require a current-employee check; REQ-37 requires admin-readable audit). PM-2 (whether a screen exists) does not affect the API operation. **Scope note:** employee lookup is the one genuine addition to CTR-01 exposure (a new exposed data set). It needs spec-owner/PM confirmation, not only PE approval, before ADR acceptance. See §12 (S-1): CTR-01's entry-point cell in the spec should be edited to name them before the spec merges.

### 3.7 Token verification (resolves FF-06)

**Decision (TDD_ONLY):** the SSO-issued access token is verified by the platform `AuthMiddleware` (RS256, public key from configuration). Only `user_id` from `request.state.auth` is consumed. `tenant_id` and `role` are not used for any decision; the `AuthContext` model carries them as optional and ignored. Per-project tier and admin/leadership status are derived in `EntitlementService`, never from token claims. This is a documented single-tenant deviation from the platform default, recorded in README and as-built at implementation. **Unverified premise:** that the organisation SSO issues RS256 JWTs verifiable with a static public key (see §9 row D-1).

---

## 4. ADR resolutions

| Finding | Classification | ADR file / TDD section | product_constraints | Product exclusions | Recommendation / default | Status | Digest |
|---------|----------------|------------------------|---------------------|--------------------|--------------------------|--------|--------|
| FF-01 | ADR_REQUIRED | `docs/specification/adr/adr-001-tier-projection-component.md` | `[REQ-06, REQ-07, REQ-16, REQ-23, REQ-24]` | REQ-06, REQ-23; PM-1 | One projection component; per-tier response types | Draft | `sha256:d3bafc1107fa914e94bc5962252a3c9d3d4fe60b2e9de70c65bddfb6ce3d15e1 93813476dfa84c574ddf57f4c213ee9592ad9ee21af2f7d5e0ca315cedc66103 7e5b54568dc51d454934c181713ae0944559b95feac5b7239a6fbc2ea3c19062 951af110c230bb8af7dd8809831a96a866f959cfb34374a718c0e405ee84b48b ccf4b866767030a5b62daddaad92aa1fd4648964a82f30b718cbeb7115a20505 ` |
| FF-02 | ADR_REQUIRED | `docs/specification/adr/adr-002-tier-safe-search.md` | `[REQ-15, REQ-16, REQ-23]` | REQ-15, REQ-16, REQ-23 | Postgres per-caller query over per-tier generated search columns | Draft | `sha256:fd54e7de8d12eb90ba64ba6cbf72fc0a479cc8f8c60a22b039ce234f4d3ce7df` |
| FF-03 | ADR_REQUIRED | `docs/specification/adr/adr-003-directory-integration.md` | `[REQ-07, REQ-08, REQ-33, REQ-34]` | REQ-08, REQ-33, REQ-34 | Live lookup per request, request-scoped memo only, bulk call for aggregate views | Draft | `sha256:f2b0f0c950a62f54c1ffdd9ad0d0c1fee2f3014479f07157c7c5098926f8a324` |
| FF-04 | ADR_REQUIRED | `docs/specification/adr/adr-004-audit-persistence.md` | `[REQ-37]` | REQ-37 | Audit entry inserted in the business transaction; append-only by database privileges | Draft | `sha256:703f9e93facd6b804da5ef0ffa98f1f26849130519d569ca95e183c5c1a3e157` |
| FF-05 | ADR_REQUIRED | `docs/specification/adr/adr-005-conflict-marker.md` | `[REQ-36]` | REQ-36 | Integer version per aggregate; `If-Match` / `ETag`; 412 / 428 | Draft | `sha256:ccf4b866767030a5b62daddaad92aa1fd4648964a82f30b718cbeb7115a20505` |
| FF-04 (denial path) | TDD_ONLY | §9 row FF-04b | `[REQ-38]` | REQ-38 | Denial entry written in its own transaction after the denial decision; a failed denial write is logged at ERROR and does not change the response (engineering default; revisit trigger: reviewers need denial completeness guarantees) | Resolved | N/A |
| FF-06 | TDD_ONLY | §3.7, §9 row FF-06 | `[REQ-07, REQ-08]` | none | Verify with platform middleware; consume `user_id` only | Resolved (premise D-1 open) | N/A |
| FF-07 | TDD_ONLY | §3.6, §12 S-1 | `[REQ-10, REQ-13, REQ-14, REQ-30, REQ-34, REQ-37]` | PM-2 (screen only) | Add employee lookup and audit read; fix coverage-view inputs | Resolved (spec edit S-1 pending) | N/A |
| FF-10 | DEFERRED_WITH_DEFAULT | §9 row FF-10 | `[REQ-17, REQ-19, REQ-20, REQ-21]` | none | UTC day arithmetic with a DI-supplied clock; revisit if Ops/PMO needs a local day boundary | Deferred | N/A |

**Derived counts:**

- ADR_REQUIRED: 5
- TDD_ONLY: 3
- DEFERRED_WITH_DEFAULT: 1
- Draft ADR files created: 5
- Missing/broken ADR files: 0

**Split note:** the independent re-read found ADR-003 and ADR-004 each carried a second decision (failure policy; denial persistence). Both moved here (§6, §9).

**Disposition grounding:** all rows record "none found — new capability (`src/` absent)". Qualification (named behavioural difference) is in each ADR's options table; ADR-001 option C is annotated as effectively foreclosed. FF-06/FF-07 do not qualify as ADRs: a single reversible mapping, and an omission fix in an existing contract.

---

## 5. Test policy

Vocabulary: **unit** = single component, no I/O, doubles for collaborators. **integration** = exactly one named boundary exercised for real. **live** = human-run verify under `tests/verify` against a running service (not CI).

| Module / area | Unit | Integration (boundary named) | Live verify | Golden strategy |
|---------------|------|------------------------------|-------------|-----------------|
| `TierProjectionService` / tier models | Every tier × viewer matrix cell; field-set equality per type; masked-descriptor substitution | none | One Basic-only probe per read/search surface (record, list, search) | Exact: field-name sets per type |
| Route coverage | Enumerates registered routes; fails if a project-returning route skips projection | none | none | Exact |
| `EntitlementService` | Matrix rows, admin-owner approval states, final-team rules, revocation on next call | Postgres (membership queries) | Journeys J-03, J-05, J-06 | Exact |
| Search repository | Query composition per tier (SQL text/params) | Postgres: seeded rows with hidden-only terms; counts/facets/empty-reason | J-02 + seeded 10k load check when a wave is submitted for acceptance | Exact for membership; none for rank order |
| `DirectoryClientService` | Mapping, memoisation, failure → typed error | Directory contract test against recorded fake; once against the real directory when reachable | Exited-identity probe (needs an exited test identity) | Exact on mapped fields |
| Audit / denial repos | Entry shape; failure aborts transaction (fake session) | Postgres: privilege test — update/delete rejected for the app role | CAP-02 probe | Exact |
| Conflict marker | Version increments; stale expected version → `ConflictError` | Postgres: two sessions, compare-and-set | CAP-01 | Exact |
| Time-dependent rules (REQ-17/19/20/21) | Injected clock, boundary days | none | J-07, J-08 | Exact |

**CI-gating safeguard (FF-09 default):** unit and the named integration tests run in `make check` / `make test`; the projection-coverage and matrix tests are the merge-gating tier-leak guard. Live probes are run by a human when a wave is submitted for acceptance. **FF-11:** live keeps a single journey plus a lowest-tier negative probe for each surface; matrix cells stay in unit.

**Determinism:** no AI output. Search rank order is not asserted; membership and counts are.

---

## 6. Error handling strategy

| Failure mode | Originates | Propagation | Recovery |
|--------------|-----------|-------------|----------|
| Token invalid/absent | `common/auth` | `UnauthorizedError` → 401 envelope | Terminal for request |
| Directory unreachable / bad response | `DirectoryClientService` | `DirectoryUnavailableError` → mapped to denial (fail closed), ERROR log | Terminal for request; next request retries |
| Caller not employed | `EntitlementService` | `UnauthorizedError` + denial record | Terminal |
| Above-tier read of a record | `TierProjectionService` caller | Tier-limited response (no error) + denial record | n/a |
| Validation failure | edge models / business service | `ValidationError` → 422 with per-field detail | Caller corrects |
| Version mismatch | `ProjectRepository.update_if_version` | `ConflictError` → 412; missing marker → 428 | Caller re-reads, re-submits |
| Audit append fails | `AuditRepository` | `AuditWriteError`; transaction rolled back → 500 envelope | Terminal; no partial change |
| Denial record fails | `DenialRepository` | Logged ERROR; response unchanged | Swallow only here, and logged (no silent swallow) |
| Non-owner/non-admin write | business service | `ForbiddenError` → 403 + denial record where a tier is involved | Terminal |

`fail-fast.mdc` applies: no defensive fallbacks other than the single documented denial-record case.

---

## 7. Observability contract

| Module | Log level | Structured fields | Notes |
|--------|-----------|-------------------|-------|
| API edge | INFO / WARNING | `request_id`, `user_id`, `route`, `status`, `duration_ms` | `request_id` from correlation middleware |
| `DirectoryClientService` | ERROR on failure; DEBUG on lookup | `request_id`, `operation`, `latency_ms`, `error_type` | Never logs directory payloads |
| `EntitlementService` | DEBUG | `user_id`, `project_id`, `tier` | No Commercial values logged |
| `TierProjectionService` | WARNING on any denial | `user_id`, `project_id`, `requested_tier`, `granted_tier` | Mirrors the denial record |
| Audit / denial repos | INFO (audit append), ERROR (denial write failed) | `event_type`, `project_id`, `actor_id` | Content is in the table, not the log |
| Coverage / measures | INFO | `period`, `measure`, `numerator`, `denominator` | Product metrics (spec NFR) |

Client names, contract values and commercial contacts are never written to logs (`logging-loguru.mdc`).

---

## 8. Data contract ownership

| Schema / data type | Owner (defines + validates) | Validation layer | Versioning |
|--------------------|----------------------------|------------------|------------|
| `BasicProject`, `TeamProject`, `CommercialProject` | `src/models/project_models.py`; built only by `TierProjectionService` | edge (response) | CTR-01 rules: additive OK; moving a field between tiers is breaking |
| `ProjectDetail` (full-detail, internal) | `src/models/` | repository boundary | Internal; migrations via Alembic |
| `AuthContext` | `src/models/auth_models.py` | edge | Internal |
| Audit entry, denial entry | `src/models/audit_models.py`; tables owned by `database/postgres/schema` | repository (insert shape) | Append-only; additive columns only |
| Concurrency `version` | `ProjectRepository` | repository | Part of CTR-01; additive |
| Search columns (per-tier tsvector) | schema / migration | database | Regenerated by migration when a field changes tier |
| Back-filled marker; handover-completion timestamp (FF-14) | `src/models/` + schema | repository | Added to data model at plan time (AF-3) |
| Value-list entries | `src/models/` + schema | edge + repository (unique name) | Internal |

---

## 9. Resolved engineering decisions

| Finding ID | Owner | Status | Question | Resolution | Required by | Default if deferred | Evidence / reference |
|------------|-------|--------|----------|------------|-------------|---------------------|----------------------|
| FF-01 | PE | resolved | Tier enforcement point | ADR-001 option A | plan | n/a | ADR-001 |
| FF-02 | PE | resolved | Tier-safe search | ADR-002 option A | plan | n/a | ADR-002 |
| FF-03 | PE | resolved (verification open: D-1) | Directory integration | ADR-003 option A | plan | Fail closed (Q-02, confirmed) | ADR-003 |
| FF-04 | PE | resolved | Audit / denial persistence | ADR-004 option A | plan | n/a | ADR-004 |
| FF-04b | PE | resolved | Where denial entries are persisted and what a failed write does | Own transaction after the denial decision, same database; failure logged at ERROR, response unchanged (denial still returned). Fail-open for the *log* only, never for access | plan | n/a | REQ-38; ADR-004 context |
| FF-05 | PE | resolved | Conflict marker shape | ADR-005 option A | plan | n/a | ADR-005 |
| FF-06 | PE | resolved | Platform JWT middleware vs per-project entitlement | §3.7: verify token, consume `user_id` only | plan | n/a | `architecture.mdc` |
| FF-07 | PE | resolved | CTR-01 operation gaps | §3.6: add employee lookup, audit read, coverage inputs; spec edit S-1 | before spec merge | n/a | CTR-01 |
| FF-08 | PE | deferred to plan | Scaffold wave | Plan must open with a scaffold wave (toolchain, CI job, `tests/README.md`, harness section) | plan | Scaffold wave first | feasibility FF-08 |
| FF-09 | PE | resolved | CI-gating tier-leak guard | §5: the unit matrix and the route-coverage test block merges; the human-run probes are a second layer | plan | as stated | MDC testing rule, CI section |
| FF-10 | PE | deferred with default | Calendar semantics for date arithmetic and the time source | Day arithmetic in UTC; a `Clock` dependency supplied through DI; "today" and period bounds computed from it | plan | UTC day arithmetic | revisit if Ops/PMO needs a local-time boundary — that is a PM question (REQ-20 wording) |
| FF-11 | PE | resolved | Unit vs live overlap | §5 | plan | n/a | MDC testing rule, verify section |
| D-1 | PE | deferred with default | Verify A-1/A-9 and §3.7 premise against the real SSO/directory: can the directory answer employment and group questions at request frequency, does it offer a batch call, and what token format does the SSO issue | Verification task is the first item of the plan's directory wave; ADR-003 may be accepted by PE conditional on it | plan wave 1 | Fail closed; if bulk lookup missing, aggregate views issue batched single lookups; if token is not a static-key JWT, add a token-verification adapter in `infra_services/` (no spec change) | A-1, A-9, R-1 |

---

## 10. Routed out — product questions (PM)

| ID | Owner | Status | Question | Blocking | Required by | Default if deferred | Evidence | Resolution reference |
|----|-------|--------|----------|----------|-------------|---------------------|----------|----------------------|
| PM-1 | PM | open | Which tier carries the real client name of a masked project? | no | plan | Team tier and above. Tier placement is one row in the model hierarchy (ADR-001) and one search column (ADR-002); either answer changes data, not architecture | feasibility FF-13; spec field model | pending |
| PM-2 | PM | open | Is an admin audit view needed in v1 beyond the API operation? | no | plan | API operation only (§3.6) | REQ-37 | pending |

---

## 11. Routed out — domain clarifications (SME)

| ID | Owner | Status | Question | Blocking | Required by | Default if deferred | Evidence | Resolution reference |
|----|-------|--------|----------|----------|-------------|---------------------|----------|----------------------|
| — | — | — | None | — | — | — | — | — |

---

## 12. Fix disposition

| ID | Status | Item | Target/evidence | Result digest |
|----|--------|------|-----------------|---------------|
| S-1 | suggested-fix (needs spec-owner/PM confirmation) | Name employee lookup and audit read in CTR-01 entry points; fix coverage-view inputs | `docs/specification/product/INIT-PROJCAT-001.md` CTR-01 row; not edited here (approved spec; edit via spec revision on the same branch) | N/A |
| AF-1 | suggested-fix | Spec header "Spec PR: pending" / "Existing spec PR: none" is stale (PR #2) | spec header, PR readiness table, References | N/A |
| AF-2 | suggested-fix | Confirm PR base `develop` vs `main` at forge time | forge | N/A |
| AF-3 | planned-auto-fix | Back-filled marker and handover-completion timestamp in data model | plan data-model tasks (§8) | N/A |
| S-2 | suggested-fix | State UTC-day / injected-clock rule in the spec's NFR or REQ-17/19/20/21 notes | spec | N/A |

No artifact other than the new TDD and ADR files was edited by this run.

---

## 13. Implementation readiness verdict

| Gate | Status |
|------|--------|
| All T1–T12 checks | PASS (see check summary; T12 lint run on all ADRs and TDD) |
| Engineering decisions resolved | 9 resolved, 3 deferred with defaults (FF-08, FF-10, D-1) |
| Draft ADR files written | 5 files / 5 required |
| Product-boundary integrity (T12) | PASS |
| PM questions outstanding | 2 — PM-1, PM-2 (non-blocking, defaults stated) |
| Domain questions outstanding | 0 |
| Selected workflow outcome | `pass` — all engineering items resolved or deferred with defaults; no ADR depends on behaviour absent from approved REQs |
| Ready for PE review | YES |
| **Ready for /spec-implementation-plan** | **NO — final exact-head PE approval required** |

---

## Check summary

| Check | Status | Notes |
|-------|--------|-------|
| T1 Module boundaries | PASS | All modules new; grounding = `src/` absent |
| T2 Interface contracts | PASS | §3.1–3.7 |
| T3 NEW-ADR dispositions | PASS | 5 ADR_REQUIRED, each with a named behavioural difference |
| T4 Test policy | PASS | §5; each integration row names its boundary |
| T5 Error handling | PASS | §6 |
| T6 Observability | PASS | §7 |
| T7 Data contract ownership | PASS | §8 |
| T8 Dependency graph | PASS | Import-linter contracts in §2 extend the MDC set; no cycles |
| T9 Engineering questions zero | PASS | D-1 deferred with default and trigger |
| T10 PE review readiness | PASS | Files listed below; no approval claimed |
| T11 ADR artifact integrity | PASS | 5 files under `docs/specification/adr/`, Draft, digests in §4 |
| T12 Product-boundary integrity | PASS | Lint PASS on 5 ADRs and TDD (TDD §9 column header is a template-mandated false positive); independent subagent re-read found 4 ADRs with minor leakage or bundled decisions — fixed (see split note) and lint re-run |

---

## Forge / PR instructions

> Persist locally; publish via `/commit-workspace` to the Draft spec PR. No commit, push, label or PR action was taken by this skill. Gate 2 stays `spec-pending`.

PE review package: this file and `docs/specification/adr/adr-001-…` through `adr-005-…`.

PE review checklist:
- [ ] T1 Module boundaries — can I draw the box?
- [ ] T2 Interface contracts — shapes and invariants specified?
- [ ] T3 ADR dispositions — files exist; TDD-only / deferred rationales valid
- [ ] T9 Zero unresolved PE items (D-1 is the one verification to schedule)
- [ ] T11 ADR artifact integrity
- [ ] T12 product-boundary integrity; re-run `adr_boundary_lint.py --strict` before marking Accepted
- [ ] Decide on S-1 (CTR-01 spec edit) before spec merge

---

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: spec-technical-review
  outcome: pass
  artifact:
    path: docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md
  blockers: []
  signals:
    source_freshness: CURRENT
    ready_for_pe_review: true
    ready_for_plan: false
    adr_required: 5
    draft_adrs:
      - path: docs/specification/adr/adr-001-tier-projection-component.md
        digest: sha256:d3bafc1107fa914e94bc5962252a3c9d3d4fe60b2e9de70c65bddfb6ce3d15e1 93813476dfa84c574ddf57f4c213ee9592ad9ee21af2f7d5e0ca315cedc66103 7e5b54568dc51d454934c181713ae0944559b95feac5b7239a6fbc2ea3c19062 951af110c230bb8af7dd8809831a96a866f959cfb34374a718c0e405ee84b48b ccf4b866767030a5b62daddaad92aa1fd4648964a82f30b718cbeb7115a20505 
      - path: docs/specification/adr/adr-002-tier-safe-search.md
        digest: sha256:fd54e7de8d12eb90ba64ba6cbf72fc0a479cc8f8c60a22b039ce234f4d3ce7df
      - path: docs/specification/adr/adr-003-directory-integration.md
        digest: sha256:f2b0f0c950a62f54c1ffdd9ad0d0c1fee2f3014479f07157c7c5098926f8a324
      - path: docs/specification/adr/adr-004-audit-persistence.md
        digest: sha256:703f9e93facd6b804da5ef0ffa98f1f26849130519d569ca95e183c5c1a3e157
      - path: docs/specification/adr/adr-005-conflict-marker.md
        digest: sha256:ccf4b866767030a5b62daddaad92aa1fd4648964a82f30b718cbeb7115a20505
    pm_open_nonblocking: [PM-1, PM-2]
    deferred_with_default: [FF-08, FF-10, D-1]
    codegraph: unavailable (greenfield, no src/)
  next_candidates:
    - technical-review-approval
  human_checkpoint: true
  external_action: false
  forge:
    action: commit_workspace
    draft: true
    head: chore/INIT-PROJCAT-001-spec-projcat-api
    commit_paths:
      - docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md
      - docs/specification/adr/adr-001-tier-projection-component.md
      - docs/specification/adr/adr-002-tier-safe-search.md
      - docs/specification/adr/adr-003-directory-integration.md
      - docs/specification/adr/adr-004-audit-persistence.md
      - docs/specification/adr/adr-005-conflict-marker.md
```
