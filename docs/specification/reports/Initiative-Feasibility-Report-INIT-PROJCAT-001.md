# Feasibility report — INIT-PROJCAT-001

| Field | Value |
|-------|-------|
| Initiative | INIT-PROJCAT-001 |
| Spec | `docs/specification/product/INIT-PROJCAT-001.md` (branch tip `f607c72`) |
| PRD digest | `sha256:dbb5484d75a655e5a847e987bd357858366fcecf90bcebfb4982546874e0c789` (recomputed from `projcat-meta/prd/INIT-PROJCAT-001.md`: match) |
| Impact map / revision | `projcat-meta/prd/reports/Impact-Map-INIT-PROJCAT-001.md` / `3` |
| Repo scope digest | `sha256:d358ec27359660bd8ede2caee7d50b767a22367fb74b42b0daaa21f20b760fa2` (recomputed from the map's H2 payload for `projcat-api`: match) |
| Approved meta PR head | `a614c99907068c4ec2c8df6735ebf67ee99fbbc7` |
| Impact-map approval | Review `PRR_kwDOWUo4tM8AAAABe4PnXw`, `devendra-tarento`, APPROVED, 2026-12-16T08:21:12Z, `commit_id` = approved head (verified via GitHub API; an earlier approval `PRR_…LJ9A` is on the same head) |
| Source freshness | **CURRENT** — H1, H2, H3 and G1 all match; meta `develop` has no `prd/` change after `6bbada1`; local spec branch tip equals `origin` tip |
| Repo | tarento-sdd-poc-0538/projcat-api |
| Date | 2026-12-17 |
| Branch | `chore/INIT-PROJCAT-001-spec-projcat-api` — spec PR #2 (Draft, `spec-pending`) |
| Initiative segment | `INIT-PROJCAT-001` |
| Status | Draft |
| Review deadline | 2026-12-22 |
| Deciders | PM: per PRD owner · Domain SME: none required |

## Summary

The spec is **buildable in principle but nothing exists yet to build on**:
`projcat-api` is greenfield (no `src/`, no `tests/`, no `pyproject`/Makefile, no
ADRs, placeholder CI). Every REQ is new behavior, and the MDC rule set
(`python-services-rules` v0.5.12) already fixes the stack: layered FastAPI,
Postgres via repositories, Alembic, injector DI, loguru. The three largest
risks are not stack choices but five **undocumented architecture decisions**
that independent implementers could resolve incompatibly and that decide
whether the "no field above tier ever leaks" invariant holds: where tier
enforcement lives, how search applies it, how directory identity and exit
status are read, how audit/denial records are persisted atomically, and the
shape of the conflict marker in CTR-01. The Q-08 performance target
(p95 ≤ 2 s at 10,000 projects / 100 users) is **achievable** at this data size
with a single per-viewer entitlement-scoped query; keep the PRD target.

Recommendation: do not merge the spec yet. Run `/spec-technical-review` to
produce ADRs for FF-01…FF-05 and resolve FF-06/FF-07; then plan.

**Findings:** 14 total (0 Critical, 7 Should fix, 4 Verify, 3 Gap)

### Derived counts (lane × severity)

| Lane | Blocking open | Non-blocking open | Resolved |
|------|---------------|-------------------|----------|
| PM | 0 | 2 | 0 |
| PE / ADR | 7 | 4 | 0 |
| Domain | 0 | 0 | 0 |
| Auto-fix | 0 | 3 | 0 |

| Severity | Unresolved count |
|----------|------------------|
| Critical | 0 |
| Should fix | 7 |
| Verify / Gap (informational) | 7 |

### Selected workflow outcome

| Field | Value |
|-------|-------|
| Outcome | `findings` |
| Rationale | Rows 1–4 of the rubric do not match (fresh, no failure, no gate hold, no blocking PM/domain item); row 5 matches: seven unresolved blocking PE/ADR findings (FF-01…FF-07) |
| Next (from workflow) | `spec-technical-review` |

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | None. `tests/` absent | `ls tests` → no such directory |
| Live verify | None. `tests/verify/`, `tests/_helpers/`, `tests/config.yaml.example` absent; `tests/README.md` is linked from `AGENTS.md` but does not exist | `AGENTS.md` "Run and verify"; `ls tests` |
| Toolchain | None. No `pyproject.toml`, `Makefile`, `.importlinter`, `scripts/create_postgres_migration.sh`, `postgres_migrations/` | repo root listing |
| CI | Placeholder only (`echo`); job name `ci` | `.github/workflows/ci.yml` |
| As-built | Empty table, "Greenfield repository" | `docs/specification/as-built/implementation-status.md`; no `## Testing harness` section yet (profile `as_built.harness_section`) |
| ADRs | `docs/specification/adr/` absent | `docs/specification/README.md` "none yet" |
| Codegraph | Unavailable (no source) | — |

## Traceability matrix

All rows: **Code evidence = none (greenfield; `src/` absent)**. Status **gap** means "new, to be built", not a defect. Unit/Verify columns show whether the named test area exists today (none do).

| Spec REQ / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| REQ-01–05, 24, 31 / CAP-01 | Record create/edit/back-fill, planned-end history, links | none | planned, `tests/unit/` absent | planned, J-01/J-08 | gap |
| REQ-06–09, 29, 32, 33, 35 / CAP-02 | Per-project cumulative tiers, entitlement per request, admin/leadership rules | none | planned | planned, J-02/03/06/09 | gap |
| REQ-10, 11 / CAP-03 | Membership add / roll-off | none | planned | planned, J-03/J-05 | gap |
| REQ-09, 11–14, 30, 34 / CAP-04 | Final team, handovers, ownership, custodians | none | planned | planned, J-04/05/06 | gap |
| REQ-15, 16 / CAP-05 | Search + filters, tier-safe | none | planned | planned, J-02 | gap |
| REQ-17–21, 34 / CAP-06 | Review/stale/overdue flags, coverage measures | none | planned | planned, J-07/J-08 | gap |
| REQ-22, 23 / CAP-07 | Confidential masking | none | planned | planned, J-02 | gap |
| REQ-25–28 / CAP-08 | Value lists, retire/merge, requests | none | planned | planned, J-10 | gap |
| REQ-36 | Conflict on concurrent edit | none | planned | planned, CAP-01 | gap |
| REQ-37, 38 | Durable audit, denial log | none | planned | planned, CAP-02 | gap |
| CTR-01 | Provider contract to projcat-web | none; `tests/verify` / `tests/unit` contract tests "planned" | planned | planned | gap (see FF-07) |

## ADR traceability (F13)

ADR pass: `docs/specification/adr/` does not exist → no Accepted ADRs; nothing to conflict with. Every architecture-level REQ group therefore has `NEW-ADR` or is MDC-bound.

MDC pass (read: `code-guidelines-index`, `architecture`, `http-api-conventions`, `testing-verify-flows`, `fail-fast`, `infra-services`, `repository-pattern`, `database-migrations`, `logging-loguru`; skipped as out of the spec's domain: `python-imports`, `python-tooling`, `strong-typing`, `pydantic-schemas`, `dependency-injection` — these constrain *how* code is written, not what the spec asks; they apply at plan/implement time).

| Spec REQ / wave | Relevant ADR(s) | Status | Code evidence | Finding |
|-----------------|-----------------|--------|----------------|---------|
| REQ-06, 07, 16, 23 / CAP-02, CAP-07 | NEW-ADR | missing ADR | none found — new capability (`src/` absent; would live under `src/business_services/` per `architecture.mdc`) | `ALTERNATIVE: a single tier-projection component in the business-service layer that every read and search path must call, versus per-route field filtering in each handler, versus database-level row and column views per tier` |
| REQ-15, 16 / CAP-05 | NEW-ADR | missing ADR | none found — new capability (no `src/`; repositories under `src/database/postgres/repository/` per `repository-pattern.mdc`) | `ALTERNATIVE: Postgres full-text and trigram queries built per caller tier from the entitlement join, versus a separate search engine with post-filtering of hits, versus per-tier denormalised search documents` |
| REQ-07, 08, 33, 34 / CAP-02, CAP-04 | NEW-ADR | missing ADR | none found — new capability (outbound directory client would be `src/infra_services/*_client_service.py` per `infra-services.mdc`) | `ALTERNATIVE: a live directory lookup on every request, versus a short-lived cache with bounded staleness, versus a periodically synchronised local employee table, for identity, exit status and admin-group membership` |
| REQ-37, 38 | NEW-ADR | missing ADR | none found — new capability (no `src/`; audit writes would sit beside repositories in `src/database/postgres/`) | `ALTERNATIVE: audit rows written in the same database transaction as the audited change with append-only enforcement by database privileges, versus an outbox or event stream consumed by a separate audit store, with the denial log on a distinct non-transactional path` |
| REQ-36 / CTR-01 | NEW-ADR | missing ADR | none found — new capability (no `src/`) | `ALTERNATIVE: a per-record version counter returned on read and echoed on write through If-Match semantics, versus comparing last-edited timestamps, versus pessimistic row locking during an edit session` |
| REQ-01–05, 10–14, 17–31, 25–28 (storage, framework, migrations, logging, DI) | none needed | aligned (MDC-bound) | none found — new capability | none: stack is fixed by `infra-services.mdc`, `repository-pattern.mdc`, `database-migrations.mdc`, `architecture.mdc`, `logging-loguru.mdc`; no incompatible choice remains |

## Governance findings (F13–F14)

| ID | Check | Spec quote | Governing doc | Finding |
|----|-------|------------|---------------|---------|
| FF-01 | F13 | "The API never returns a field above the caller's tier for that project" | none yet (NEW-ADR) | `ALTERNATIVE: a single tier-projection component in the business-service layer that every read and search path must call, versus per-route field filtering in each handler, versus database-level row and column views per tier` |
| FF-02 | F13 | "A tech-stack filter matches projects that include the value" | none yet (NEW-ADR); related `repository-pattern.mdc` | `ALTERNATIVE: Postgres full-text and trigram queries built per caller tier from the entitlement join, versus a separate search engine with post-filtering of hits, versus per-tier denormalised search documents` |
| FF-03 | F13 | "exit status from the directory applies on the next request" | none yet (NEW-ADR); related `infra-services.mdc` | `ALTERNATIVE: a live directory lookup on every request, versus a short-lived cache with bounded staleness, versus a periodically synchronised local employee table, for identity, exit status and admin-group membership` |
| FF-04 | F13 | "The audited operation is not committed; caller receives an error" | none yet (NEW-ADR); related `repository-pattern.mdc` | `ALTERNATIVE: audit rows written in the same database transaction as the audited change with append-only enforcement by database privileges, versus an outbox or event stream consumed by a separate audit store, with the denial log on a distinct non-transactional path` |
| FF-05 | F13 | "the prior-state marker needed for conflict detection (REQ-36)" | none yet (NEW-ADR); related `http-api-conventions.mdc` | `ALTERNATIVE: a per-record version counter returned on read and echoed on write through If-Match semantics, versus comparing last-edited timestamps, versus pessimistic row locking during an edit session` |
| FF-06 | F14 | "authenticated as the viewer's SSO identity" | `architecture.mdc` (JWT verification, non-issuer services) | Spec's SSO identity with per-request entitlement does not map onto the MDC middleware contract: `AuthMiddleware` sets `request.state.auth` with `user_id`, `tenant_id`, `role` from a platform-issued RS256 JWT. This service has no tenant concept and derives role per project at request time, not from a token claim. Either the SSO token *is* the verified JWT and only `user_id` is used (then say so), or this is a documented deviation needing a PE decision. Decide with FF-03 |
| FF-07 | F9 | "Logical operations of the Catalogue API … Concrete routes and schemas are decided in technical review" | `http-api-conventions.mdc`; CTR-01 | CTR-01's entry-point list omits operations the REQs require: (a) employee lookup/validation for REQ-10, 13, 14, 30 ("must be a current employee") — projcat-web cannot build a person picker without it; (b) an admin-only audit read for REQ-37 ("readable only by admins"); (c) the coverage-view listing for REQ-34 is named but not its inputs. CTR-01 is the contract projcat-web will be specified against, so omissions here become a breaking change later (spec's own compatibility rule). Add the operations or state they are out of CTR-01 |

## Findings by severity

### Critical
| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | none | — |

### Should fix
| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| FF-01 | F13 | NEW-ADR: tier enforcement mechanism. Decides whether leakage is prevented structurally or by per-endpoint discipline. Highest-impact failure per the spec's own negative-path table | REQ-06; negative path "Viewer reads a project directly"; `src/` absent |
| FF-02 | F13 | NEW-ADR: tier-safe search incl. counts, facets, snippets and the J-02 "which filter produced no results" breakdown, which is itself a per-viewer count | REQ-15, 16, 23; J-02 |
| FF-03 | F13 | NEW-ADR: directory integration. Also unproven: REQ-34 needs exit status for *all* owners/active members at coverage-view time, not just the caller — requires a bulk or synced source (A-1, A-9 unverified) | REQ-07, 08, 33, 34; A-1, A-9; Q-02 |
| FF-04 | F13 | NEW-ADR: audit and denial persistence. The REQ-37 rule "unaudited change is worse than a failed save" forces atomicity with the business write; REQ-38 denials have no write to be atomic with | REQ-37, 38; negative path "Audit write cannot be completed" |
| FF-05 | F13 | NEW-ADR: conflict marker is part of CTR-01 input and output shapes, so the choice is cross-repo, not local | REQ-36; CTR-01 |
| FF-06 | F14 | MDC auth contract vs SSO per-request entitlement (see table above) | `architecture.mdc`; spec CTR-01 entry point |
| FF-07 | F9 | CTR-01 operation gaps (see table above) | REQ-10, 13, 14, 30, 34, 37; CTR-01 |

### Verify / Gap (informational — signals only)
| ID | Check | Severity | Finding | Evidence |
|----|-------|----------|---------|----------|
| FF-08 | F1/F6 | Gap | Greenfield scaffold is a precondition the spec does not mention: `pyproject`, `Makefile` (`make check`, `make test`), `.importlinter` contract, `scripts/create_postgres_migration.sh` / `run_postgres_migration.sh`, `tests/README.md` (already linked from `AGENTS.md`), `tests/config.yaml.example`, as-built `## Testing harness`, a real `ci` job. `AGENTS.md` "Run and verify" points at files that do not exist. The plan needs a scaffold wave before any REQ wave | `.cursor/rules/python-tooling.mdc`, `database-migrations.mdc`, `testing-verify-flows.mdc`; repo listing |
| FF-09 | F3/F8/F11 | Verify | Live verification needs infrastructure beyond the REQ list: a seeded 10,000-project dataset (NFR Performance), distinct test identities per tier (Basic-only, member, final-team, owner, admin, admin-owner, leadership, exited), and a way to obtain tokens/directory state for them from the SSO (`testing-verify-flows.mdc` "Token acquisition" requires real identity-provider tokens by default). Live checks are not CI (`make check` / `make test` only), so tier-leak probes would not gate merges. Decide at planning what is the CI-gating tier-leak safeguard (unit-level) vs the live probe | NFR table; `testing-verify-flows.mdc` "CI vs live verify" |
| FF-10 | F10 | Verify | Time semantics undefined: "from the day after the planned end date", "today", 90-day review cycle, 30-day grace, "period start/end". No time zone, day boundary or clock source is stated; tests need an injectable clock. Default proposed: UTC calendar days, clock injected via DI. PE lane, non-blocking | REQ-17, 19, 20, 21 |
| FF-11 | F7 | Verify | Most REQs cite "unit; live". Keep to `testing-verify-flows.mdc`: tier/entitlement logic and branches belong to unit tests; live verify holds one journey and one Basic-only negative probe per read/search surface, not a re-run of every matrix cell | spec Evidence layer column |
| FF-12 | F5 | Gap | Spec status text and header say "Spec PR: pending (not opened)", "Existing spec PR: none"; PR #2 is open with `spec-pending`. Spec proposes base `develop`; `origin/HEAD` is `main` (both exist remotely). Confirm the intended base at forge time | `gh pr list`; `git ls-remote` |
| FF-13 | F10 | Gap | PM: the field model does not state which tier delivers the real client name of a confidential project; REQ-23 only says Basic sees the descriptor, PRD §4 says employees may not see it. See PM-1 | spec field model; PRD lines 36, 105 |
| FF-14 | F10 | Gap | Data the measures need but the spec leaves implicit: a persisted "back-filled" marker (REQ-21(a) excludes back-filled records) and a closure-handover completion timestamp (grace-period test). Auto-fixable at plan time | REQ-04, REQ-21 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Scaffold | `src/main.py`, `src/app.py`, `src/configs/`, `src/logging/`, `src/di/`, `src/exceptions/`, `src/common/auth/`; `pyproject.toml`, `Makefile`, `.importlinter`, `scripts/`, `postgres_migrations/`; `.github/workflows/ci.yml` | `tests/unit/`, `tests/README.md` |
| Identity, tiering, audit (CAP-02, REQ-37/38) | `src/business_services/*_service.py`, `src/infra_services/directory_client_service.py`, `src/database/postgres/{repository,schema}/` | unit-heavy; live negative probes |
| Records and handovers (CAP-01/03/04/07) | `src/models/*_models.py`, `src/api/v1/*_routes.py` | unit + live journeys J-01, J-03…J-06 |
| Search (CAP-05) | repository query layer + search business service | unit + live J-02 + seeded load check |
| Freshness and coverage (CAP-06) | business services + repository aggregates | unit with injected clock; live J-07/J-08 |
| Value lists (CAP-08) | `src/models/`, repositories, routes | unit + live J-10 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R-1 | A-1 / A-9: the directory may not expose per-request exit status, group membership or bulk lookup. REQ-08, 33, 34 depend on it | Verify directory capabilities during technical review; spec's stated fallback (admin-maintained user list) changes REQ-08 and REQ-34 wording |
| R-2 | Tier leakage through any one of many read surfaces if enforcement is per-route (FF-01) | One projection component, import-linter contract, inspection test that enumerates routes |
| R-3 | Search timing and counts/facets leak existence of hidden or confidential records (FF-02) | Compute counts only from the viewer-visible set; include count-level cases in unit tests |
| R-4 | Q-08 p95 ≤ 2 s: low risk at 10k rows with indexed entitlement join; risk rises only if search is externalised | Keep PRD target; seeded load check at wave acceptance |
| R-5 | CTR-01 incomplete (FF-07) will force a breaking change after projcat-web specifies against it | Close operation list before this spec merges |

## Recommended spec edits

- Add to CTR-01 entry points: employee lookup/validation, admin audit read, coverage-view operation inputs (FF-07).
- State in the field model which tier carries a confidential project's real client name (PM-1; default Team).
- State a time-zone and day-boundary rule and that "today" comes from an injectable clock (FF-10).
- Refresh stale status text: "Spec PR" row, "Existing spec PR: none", header status (FF-12).
- Note in Out-of-scope or Assumptions that the scaffold (FF-08) is delivered by this initiative, not assumed present.
- No silent fixes were applied by this run.

---

## Open items by lane

| ID | Lane | Question / item | Blocking | Owner | Status | Required by | Default if deferred | Evidence | Resolution reference |
|----|------|-----------------|----------|-------|--------|-------------|---------------------|----------|----------------------|
| FF-01 | PE | Tier enforcement mechanism (NEW-ADR) | yes | PE | open | technical review | none | REQ-06 | pending |
| FF-02 | PE | Tier-safe search mechanism (NEW-ADR) | yes | PE | open | technical review | none | REQ-15/16 | pending |
| FF-03 | PE | Directory identity / exit-status integration (NEW-ADR); verify A-1/A-9 | yes | PE | open | technical review | Q-02 default fail closed | REQ-07/08/34 | pending |
| FF-04 | PE | Audit and denial persistence (NEW-ADR) | yes | PE | open | technical review | none | REQ-37/38 | pending |
| FF-05 | PE | Conflict marker shape in CTR-01 (NEW-ADR) | yes | PE | open | technical review | none | REQ-36 | pending |
| FF-06 | PE | MDC auth contract vs SSO per-request entitlement | yes | PE | open | technical review | none | `architecture.mdc` | pending |
| FF-07 | PE | CTR-01 operation gaps | yes | PE | open | technical review | none | CTR-01 | pending |
| FF-08 | PE | Scaffold wave and missing tooling | no | PE | open | plan | scaffold wave first | repo listing | pending |
| FF-09 | PE | Live-verify identities, seed data, CI-gating safeguard | no | PE | open | plan | unit-level tier tests gate CI; live probes at wave acceptance | NFR table | pending |
| FF-10 | PE | Time zone, day boundary, clock source | no | PE | open | technical review | UTC calendar days, injected clock | REQ-17/19/20/21 | pending |
| FF-11 | PE | Unit vs live overlap policy | no | PE | open | plan | per `testing-verify-flows.mdc` | spec evidence column | pending |
| PM-1 | PM | Which tier delivers a confidential project's real client name? | no | PM | open | technical review | Team tier | FF-13 | pending |
| PM-2 | PM | Is an admin audit view needed in v1 (API operation, web screen, or neither)? | no | PM | open | technical review | Admin-only API operation, no web screen in v1 | REQ-37 | pending |
| AF-1 | Auto-fix | Stale PR/status text in spec header | no | agent | open | before spec merge | n/a | FF-12 | pending |
| AF-2 | Auto-fix | Confirm PR base `develop` vs `main` | no | agent | open | forge | `develop` per spec | FF-12 | pending |
| AF-3 | Auto-fix | Name back-filled marker and handover-completion timestamp as data needs | no | agent | open | plan | include in data model | FF-14 | pending |

### PM questions (product scope, UX, priority)

#### Blocking — must resolve before spec merge
None.

#### Defer — can proceed with documented assumption
1. **PM-1.** For a confidential project, who can see the real client name? Spec says only that Basic viewers see a descriptor. Assumed: Team tier and above.
2. **PM-2.** Should admins be able to read the audit log through the API in v1, and is a screen expected? Assumed: API operation only.

### PE questions (engineering decisions — resolved by `/spec-technical-review`)

#### Blocking for implementation plan
1. FF-01 tier enforcement point. 2. FF-02 search under tiering. 3. FF-03 directory integration, with A-1/A-9 verified against the real directory. 4. FF-04 audit/denial persistence. 5. FF-05 conflict marker. 6. FF-06 auth-middleware fit. 7. FF-07 CTR-01 completeness.

#### Defer with default
1. FF-10 time semantics (UTC days, injected clock). 2. FF-09 CI-gating tier safeguard (unit level). 3. Q-07 availability target (standard internal-app). 4. Q-02 directory-down behavior: **confirmed** fail closed, consistent with `fail-fast.mdc`.

### Domain clarifications (business source-of-truth)

| # | Question | Suggested SME | Blocks |
|---|----------|---------------|--------|
| — | None | — | — |

### Auto-fixable (agent resolves later — not inside this skill)

| # | Item | Fix |
|---|------|-----|
| AF-1 | Spec header and PR readiness rows say no PR exists | Update to PR #2 / `spec-pending` |
| AF-2 | Base branch ambiguity | Confirm with forge skill |
| AF-3 | Implicit data needs for REQ-21 | Add to plan data-model tasks |

---

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | Greenfield recorded; FF-08 (Gap) |
| F2 Spec → code | PASS | All new; none existing |
| F3 Spec → verify | PASS | Nothing exists, all planned; FF-09 (Verify) |
| F4 Spec → unit | PASS | Nothing exists, all planned |
| F5 As-built drift | PASS | As-built empty; FF-12 (Gap, spec text only) |
| F6 Docs drift | PASS | FF-08 (Gap) |
| F7 Overlap risk | PASS | FF-11 (Verify) |
| F8 CI vs live | PASS | FF-09 (Verify) |
| F9 Cross-service | **FAIL** | FF-07 |
| F10 Assumptions | PASS | FF-10, FF-13, FF-14; R-1 (A-1/A-9) |
| F11 Effort drivers | PASS | Search, audit atomicity, directory freshness, measure (a) history logic, scaffold |
| F12 PM questions | PASS | PM-1, PM-2 numbered, non-blocking, defaults stated |
| F13 ADR conformance | **FAIL** | FF-01…FF-05 |
| F14 MDC conformance | **FAIL** | FF-06 |

**Check PASS** = zero unresolved blocking findings (informational OK).

---

## Next steps

**PE questions** → discuss on Draft spec PR #2; run `/spec-technical-review` next.
**PM questions** → PM-1 and PM-2 as numbered comments on the meta PRD PR (plain English). Non-blocking.
**Auto-fixable items** → leave in report; resolve in a later authorized edit.

### Forge readiness

| Item | Value |
|------|-------|
| Local report path | `docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md` |
| Target branch | `chore/INIT-PROJCAT-001-spec-projcat-api` |
| Recommended forge | `/commit-workspace` (Gate 2 stays `spec-pending`) |
| Mutations performed by this skill | **none** (report file written locally only) |

```
Draft spec PR: chore/INIT-PROJCAT-001-spec-projcat-api  (#2, spec-pending)
When ready:
  [x] Source freshness is CURRENT
  [x] All blocking PM questions answered on meta PRD PR (none blocking)
  [x] All blocking Domain clarifications answered (none)
  [ ] Spec updated for FF-07 / PM-1 / FF-10 / FF-12 (same branch, via Forge)
  [ ] Proceed: /spec-technical-review (pin routes pass and findings here)
  [ ] After spec + feasibility + TDD + plan on branch (Forge publish):
      PE sets spec-lgtm + Approve on exact head -> Ready for review -> merge
  [ ] After merge: /create-board-tickets from plan §9 -> /pre-implement -> /loop-spec
```

---

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: initiative-feasibility
  outcome: findings
  artifact:
    path: docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md
  blockers:
    - FF-01
    - FF-02
    - FF-03
    - FF-04
    - FF-05
    - FF-06
    - FF-07
  signals:
    source_freshness: CURRENT
    lane_counts: "PM 0 blocking/2 non-blocking; PE 7 blocking/4 non-blocking; Domain 0; Auto-fix 0/3"
    new_adr: true
    new_adr_ids: [FF-01, FF-02, FF-03, FF-04, FF-05]
    outcome_rationale: "Unresolved blocking PE/ADR findings (rubric row 5); no blocking PM/domain item"
    ripple_action: continue
    q08_verdict: "p95 <= 2s at 10k projects / 100 users judged achievable; keep PRD target"
    codegraph: unavailable (greenfield, no src/)
  next_candidates:
    - spec-technical-review
  human_checkpoint: false
  external_action: false
  forge:
    action: commit_workspace
    draft: true
    head: chore/INIT-PROJCAT-001-spec-projcat-api
    commit_paths:
      - docs/specification/reports/Initiative-Feasibility-Report-INIT-PROJCAT-001.md
```
