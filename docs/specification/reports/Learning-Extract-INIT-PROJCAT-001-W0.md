# Learning extract — INIT-PROJCAT-001 W0

| Field | Value |
|-------|-------|
| Wave | W0 — Scaffold, toolchain and authenticated edge |
| Initiative | INIT-PROJCAT-001 |
| Branch / head | `feature/INIT-PROJCAT-001-w0-scaffold-edge` @ `89e574d` |
| Pass-1 tip (approx) | `89e574d` (single wave commit; PR #12 head equals this SHA) |
| human_fix_detected | no |
| Date | 2026-12-29 |

## Learnings

| ID | Class | Summary | Evidence | Codify hint | Status |
|----|-------|---------|----------|-------------|--------|
| L-01 | SPEC | Plan proof for TASK-W0-01 (`make check && make test` exit 0) cannot be met on an empty tree: pytest exits 5 when it collects no tests. The agent proved it with a temporary probe test that was then deleted. | `Wave-Execution-INIT-PROJCAT-001-W0.md` § TASK-W0-01; plan §9 TASK-W0-01 | `/spec-implementation-plan`: for toolchain-first tasks, make the proof `make check` only, or state that a no-tests exit is accepted until the first test task | open |
| L-02 | SPEC | Plan names `src/di/container.py` (FILE-W0-12 / TASK-W0-02), but `dependency-injection.mdc` requires `src/di/dependency_container.py` plus `src/di/modules/`. Implementation followed the rule. The plan was not edited, so plan and tree disagree. | `Pre-Implement-INIT-PROJCAT-001-W0.md` O-2; `src/di/dependency_container.py`; `Wave-Execution-INIT-PROJCAT-001-W0.md` § Decisions | `/spec-implementation-plan`: check planned file paths against the rule MDC filenames at plan time. W7 or closure: reconcile the plan path note. | open |
| L-03 | SPEC | The `user_id` token claim name is not stated in the TDD or plan. The platform `AuthMiddleware` chassis was not available, so the middleware was written from `architecture.mdc` text. Premise D-1 (SSO issues RS256 JWTs verifiable with a static key) is still unverified. | `Wave-Execution-INIT-PROJCAT-001-W0.md` § Decisions ("Token claim", "Unconfirmed contracts carried"); `src/common/auth/auth_middleware.py` | TDD §3.7 / §9 D-1 and plan TASK-W1-01: confirm the claim name and key source against real SSO tokens in W1 | open |
| L-04 | HARNESS | `.pre-commit-config.yaml` pins black 24.10.0 and ruff v0.8.4, while Poetry installs newer versions in `.venv`. Hook formatting can differ from `make check`. CI uses `make check`, so the hooks are not the gate. | `Wave-Execution-INIT-PROJCAT-001-W0.md` § Decisions; `.pre-commit-config.yaml`, `pyproject.toml` | `python-tooling.mdc` / harness: keep one version source for formatter and linter, for example local hooks that call the venv | open |

## Signals

- verify_evidence: `make check` exit 0 and `make test` 27 passed (per the Wave-Execution report). PR #12 checks `ci` and `policy-branch-name` are SUCCESS. The live smoke `.venv/bin/python -m tests.verify.verify_access` is human-run, and the `wave-accepted` label on PR #12 is its recorded acceptance.
- human_fix_detected basis: PR #12 (Draft, base `develop`) head `89e574d` equals the local HEAD and the Pass-1 tip. It has no commits after the wave commit, no reviews and no comments. The tip therefore matches the Pass-1 intent. The items above come from execution observations, not from human corrections.
- notes: TASK-W0-05 and TASK-W0-07 were marked pending PE review in the Wave-Execution report, and no review is visible on the PR. That is a review status, not a learning, so it is not coded as an item. The plan's branch slug (`…-w0-scaffold-auth-edge`) differs from the bound head (`…-w0-scaffold-edge`). The pre-implement report recorded this as O-1 (informational), so it is not coded either.
- ENV: none.

## Ready for ground-spec?

yes. A tip exists, `wave-accepted` is on the PR, and CI is green. This artifact does not author the Ground Report or §Contracts produced, which stay with `/ground-spec`.

```yaml
learning_extract:
  initiative: INIT-PROJCAT-001
  wave: W0
  human_fix_detected: false
  items:
    - id: L-01
      class: SPEC
      summary: "Plan proof for TASK-W0-01 (make check && make test exit 0) is unsatisfiable on an empty tree: pytest exits 5 with no tests."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md#TASK-W0-01"
        - "docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md#TASK-W0-01"
      codify_hint:
        target: skill
        ref: "spec-implementation-plan"
      status: open
    - id: L-02
      class: SPEC
      summary: "Plan file path src/di/container.py contradicts dependency-injection.mdc (src/di/dependency_container.py + modules/); implementation followed the rule, plan unchanged."
      evidence:
        - "docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W0.md#O-2"
        - "src/di/dependency_container.py"
      codify_hint:
        target: skill
        ref: "spec-implementation-plan"
      status: open
    - id: L-03
      class: SPEC
      summary: "user_id claim name unspecified and platform AuthMiddleware chassis unavailable; D-1 (static-key RS256 SSO tokens) still unverified."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md#decisions-and-deviations"
        - "src/common/auth/auth_middleware.py"
      codify_hint:
        target: spec
        ref: "docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md#3.7"
      status: open
    - id: L-04
      class: HARNESS
      summary: "pre-commit pins black 24.10.0 / ruff v0.8.4 while Poetry resolves newer versions; hook formatting can diverge from make check (CI uses make check)."
      evidence:
        - "docs/specification/reports/Wave-Execution-INIT-PROJCAT-001-W0.md#decisions-and-deviations"
        - ".pre-commit-config.yaml"
        - "pyproject.toml"
      codify_hint:
        target: harness
        ref: "python-tooling.mdc"
      status: open
```

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: learning-extract
  outcome: pass
  artifact:
    path: docs/specification/reports/Learning-Extract-INIT-PROJCAT-001-W0.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W0
    human_fix_detected: false
    learning_ids: [L-01, L-02, L-03, L-04]
  next_candidates:
    - ground-spec
  human_checkpoint: false
  external_action: false
  forge:
    commit_workspace:
      action: commit_workspace
      head_ref: feature/INIT-PROJCAT-001-w0-scaffold-edge
      message: "docs(W0): learning extract for INIT-PROJCAT-001"
```
