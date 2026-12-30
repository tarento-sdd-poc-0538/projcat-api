# Learning extract — INIT-PROJCAT-001 W1

| Field | Value |
|-------|-------|
| Wave | W1 — Identity, entitlement, tier projection and audit foundation |
| Initiative | INIT-PROJCAT-001 |
| Branch / head | `feature/INIT-PROJCAT-001-w1-identity-tiering-audit` @ `30810b4` |
| Pass-1 tip (approx) | `30810b4` (single wave commit; PR #13 head equals this SHA) |
| human_fix_detected | no |
| Date | 2026-12-30 |

## Learnings

| ID | Class | Summary | Evidence | Codify hint | Status |
|----|-------|---------|----------|-------------|--------|
| L-01 | SPEC | The plan made S-1 (name audit read and employee lookup in CTR-01) a precondition "before spec merge" (DEP-03). The spec merged without it. TASK-W1-08 was built on the unconfirmed operation and the item reached `wave-signoff` still open. It ended as a spec-owner/PM comment on PR #13 with the CTR-01 text amendment deferred to the spec lane. | `Implementation-Plan-INIT-PROJCAT-001.md` DEP-03, RISK-03, TASK-W1-08; `Pre-Implement-INIT-PROJCAT-001-W1.md` O-1; `Wave-Execution-INIT-PROJCAT-001-W1.md` § Open items; PR #13 comment of 2026-12-30 | Spec lane: amend the CTR-01 row (audit read, employee lookup). `/spec-implementation-plan`: a "before spec merge" precondition needs a named gate the spec merge checks, not a note in §10. | open |
| L-02 | SPEC | TASK-W1-01 asks for D-1 verification "against the real SSO/directory". No real directory was available, so the operator deferred it and a config-backed stand-in was adopted. The plan names a TDD §9 fallback, but not "deferred, stand-in" as a valid outcome. The wave therefore proved REQ-08 and REQ-33 against the stand-in only. The `user_id` claim name from W0 L-03 is still unconfirmed. | `Implementation-Status-INIT-PROJCAT-001.md` § D-1 record; `Wave-Execution-INIT-PROJCAT-001-W1.md` § Decisions; `src/infra_services/directory_client_service.py` | TDD §9 D-1 and plan TASK-W1-01: state what is accepted when the real service is unreachable and who signs off. Before any real rollout, run `test_directory_contract.py` against the real client. | open |
| L-03 | SPEC | TASK-W1-07 says a denial is recorded for "exited/unauthenticated access". The edge denial for an unauthenticated request cannot be written: the W0 `AuthMiddleware` has no database hook and is outside the W1 file list. Only exited and unknown callers past the edge are logged. The plan text and its file list disagree. | Plan §9 TASK-W1-07; `Wave-Execution-INIT-PROJCAT-001-W1.md` § Decisions ("Denial semantics"); `Ground-Report-INIT-PROJCAT-001-W1.md` GF-03 | `/spec-implementation-plan`: when a task's behaviour needs a module owned by an earlier wave, list that module in `files[]` or narrow the wording. Decide in the spec lane whether REQ-38 covers edge denials. | open |
| L-04 | SPEC | The create-migration script refuses a second revision while the database is not at head, and applying is human-only. The plan gives TASK-W1-03 and TASK-W1-04 one revision each. The agent produced one revision for both and added the append-only trigger SQL by hand, because autogenerate emits no triggers. | `Wave-Execution-INIT-PROJCAT-001-W1.md` § TASK-W1-03/-04 and Decisions; `postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py` | `/spec-implementation-plan`: plan one revision per wave unless the human applies between tasks. Note that triggers and privileges are added by hand. | open |
| L-05 | HARNESS | `make test` and CI skip six cases when `PROJCAT_TEST_DATABASE_URL` is unset. They include the append-only trigger rejecting UPDATE, DELETE and TRUNCATE (REQ-37) and the repository round trip. They ran only on a developer's scratch Postgres, so the gate stays green without exercising them. | `Wave-Execution-INIT-PROJCAT-001-W1.md` (121 passed, 6 skipped; 127 passed on scratch Postgres); `tests/unit/database/test_audit_denial_repositories.py`; `Ground-Report-INIT-PROJCAT-001-W1.md` GF-04 | Harness: add a Postgres service to the CI job, or a `make test-db` target that fails when the variable is set but the database is unreachable. | open |
| L-06 | HARNESS | The first version of the route-coverage guard passed vacuously. FastAPI wraps included routers (`_IncludedRouter`), so `app.routes` was empty for them and nothing was checked. The final test flattens the routers, cross-checks the OpenAPI paths and asserts the classified routes were found. A guard that cannot fail would have misled the merge gate for the tier-leak rule (ADR-001). | `Wave-Execution-INIT-PROJCAT-001-W1.md` § Decisions ("Route enumeration"); `tests/unit/api/test_route_projection_coverage.py` | `python-tooling.mdc` / testing rule: a guard test must assert a non-empty target set and show one deliberate failing case. | open |
| L-07 | HARNESS | The live `verify_access` output is not kept anywhere. The `wave-accepted` label is the only record of acceptance, as in W0. Later grounding cannot see which probes ran or the audit look-at result. | `Ground-Report-INIT-PROJCAT-001-W1.md` GF-04; `Ground-Report-INIT-PROJCAT-001-W0.md`; PR #13 label event | Harness: `verify_access` prints a final summary, and the PR template asks the human to paste it into the PR comment at `wave-acceptance`. | open |
| L-08 | SKILL | TASK-W1-01's exit proof is "PE reviews the D-1 section before TASK-W1-02 starts". The loop started TASK-W1-02 under operator authorisation without that review, and the PE sign-off arrived on the PR afterwards (review of 2026-12-30T06:01:30Z). The same happened to TASK-W1-10, whose PE review is not recorded. The loop has no rule for a review-type proof that gates a later task. | `Wave-Execution-INIT-PROJCAT-001-W1.md` § TASK-W1-01 and § Open items; plan §9 TASK-W1-01, TASK-W1-10 | `/loop-spec`: treat a review-type exit proof that precedes a dependent task as a park point, or record an explicit waiver in the task row before continuing. | open |

## Signals

- verify_evidence: `make check` exit 0 (import-linter 4 kept, 0 broken) and `make test` 121 passed, 6 skipped (re-run during `/ground-spec`; the wave report also records 127 passed against a scratch Postgres). The live smoke `.venv/bin/python -m tests.verify.verify_access` is human-run; the `wave-accepted` label on PR #13 (applied by `devendra-tarento`, 2026-12-30T06:01:44Z) is its recorded acceptance.
- human_fix_detected basis: PR #13 head `30810b4` equals local HEAD and the Pass-1 tip, with no commits after the wave commit. The PR holds one review (D-1 signed off) and one spec-owner/PM comment on S-1. Neither changes code. The items above come from execution observations and review findings, not from human corrections to code.
- notes: S-1 / DEP-03 is recorded as waived in `Ground-Report-INIT-PROJCAT-001-W1.md` (GF-01); L-01 is the learning behind it. This extract was produced after `/ground-spec` for W1, so the Ground Report's GF-05 ("no Learning-Extract for W1") and its empty "Learning cited" table are out of date until it is revised to cite L-01 to L-08. No other file was changed.
- ENV: none.

## Ready for ground-spec?

yes. A tip exists, `wave-accepted` is on the PR, and `make check` and `make test` are green. `/ground-spec` already ran for W1; it should be re-run, or its learning table edited, to cite these ids.

```yaml
learning_extract:
  initiative: INIT-PROJCAT-001
  wave: W1
  human_fix_detected: false
  items:
    - id: L-01
      class: SPEC
      summary: "S-1 (audit read and employee lookup in CTR-01) was a precondition before spec merge but was never done; TASK-W1-08 was built on it and it ended as a PM waiver with the spec text amendment deferred."
      evidence:
        - "docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md#DEP-03"
        - "docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W1.md#O-1"
        - "PR #13 comment 2026-12-30"
      codify_hint:
        target: skill
        ref: "spec-implementation-plan"
      status: open
    - id: L-02
      class: SPEC
      summary: "D-1 was to be verified against the real SSO/directory; none was available, so a config-backed stand-in was adopted. The plan does not name 'deferred, stand-in' as an accepted outcome, so REQ-08 and REQ-33 are proven against the stand-in only."
      evidence:
        - "docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md#w1--d-1-record"
        - "src/infra_services/directory_client_service.py"
      codify_hint:
        target: spec
        ref: "docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md#9"
      status: open
    - id: L-03
      class: SPEC
      summary: "TASK-W1-07 promises denial entries for unauthenticated access, but the W0 middleware has no database hook and is outside the W1 file list; only exited and unknown callers past the edge are logged."
      evidence:
        - "docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md#TASK-W1-07"
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md#decisions-and-deviations"
      codify_hint:
        target: skill
        ref: "spec-implementation-plan"
      status: open
    - id: L-04
      class: SPEC
      summary: "The migration create script refuses a second revision while the database is not at head and apply is human-only, so two plan tasks that each assume a revision shared one; trigger SQL had to be added by hand."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md#task-w1-03"
        - "postgres_migrations/versions/d6bd048e4fb2_w1_projects_memberships_audit_and_.py"
      codify_hint:
        target: skill
        ref: "spec-implementation-plan"
      status: open
    - id: L-05
      class: HARNESS
      summary: "Six Postgres-only cases, including the append-only trigger and repository round trip, skip in make test and CI when the test database variable is unset, so the gate is green without running them."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md"
        - "tests/unit/database/test_audit_denial_repositories.py"
      codify_hint:
        target: harness
        ref: ".github/workflows/ci.yml"
      status: open
    - id: L-06
      class: HARNESS
      summary: "The first route-coverage guard passed vacuously because FastAPI wraps included routers; a guard that cannot fail would have misled the tier-leak merge gate."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md#decisions-and-deviations"
        - "tests/unit/api/test_route_projection_coverage.py"
      codify_hint:
        target: harness
        ref: "python-tooling.mdc"
      status: open
    - id: L-07
      class: HARNESS
      summary: "The live verify_access output is not retained; the wave-accepted label is the only record of acceptance (same as W0)."
      evidence:
        - "docs/specification/reports/Ground-Report-INIT-PROJCAT-001-W1.md#gf-04"
        - "tests/verify/verify_access.py"
      codify_hint:
        target: harness
        ref: ".github/pull_request_template.md"
      status: open
    - id: L-08
      class: SKILL
      summary: "A review-type exit proof that gates a later task (TASK-W1-01 before TASK-W1-02) was skipped under operator authorisation; the PE sign-off came afterwards on the PR, and the TASK-W1-10 review is not recorded."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W1.md#completed-tasks"
        - "PR #13 review 2026-12-30T06:01:30Z"
      codify_hint:
        target: skill
        ref: "loop-spec"
      status: open
```

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: learning-extract
  outcome: pass
  artifact:
    path: docs/specification/reports/Learning-Extract-INIT-PROJCAT-001-W1.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W1
    human_fix_detected: false
    learning_ids: [L-01, L-02, L-03, L-04, L-05, L-06, L-07, L-08]
  next_candidates:
    - ground-spec
  human_checkpoint: false
  external_action: false
  forge:
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w1-identity-tiering-audit
      message: "docs(W1): learning extract for INIT-PROJCAT-001"
```
