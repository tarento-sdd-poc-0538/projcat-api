## Pre-implement — projcat-api / W0 — Scaffold, toolchain and authenticated edge

| Field | Value |
|-------|-------|
| Artifact | `docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W0.md` |
| Initiative | INIT-PROJCAT-001 |
| Wave | W0 |
| Date | 2026-12-29 |
| Outcome | `pass` |
| Outcome reason | Spec merged with `spec-lgtm` on the merged head, board seeded (EPIC + W0–W7 as sub-issues), WorkManifest contract clean, plan PE sign-off complete, commands resolved, wave head is a `feature/INIT-*-w0-*` branch cut from `develop`. |
| Wave head context | Bound by Forge/human context: `feature/INIT-PROJCAT-001-w0-scaffold-edge` (local; equals `develop` tip `440d459`) — not opened by this skill |

---

### Gate check (prior wave)

W0 is the first wave: there is no prior Ground Report and no prior as-built row. The gate is the plan §0 PE sign-off plus the spec-merge, board-seed and contract checks. All reads below are read-only.

| Item | Required | Status |
|------|----------|--------|
| Branch context (read-only) | Bound head is `develop` or `feature/INIT-*-w{N}-*` — not open `chore/*-spec-*` | **ok** — `feature/INIT-PROJCAT-001-w0-scaffold-edge`; HEAD `440d459` == `origin/develop` tip. Slug differs from plan's `…-w0-scaffold-auth-edge` (see Observation O-1) |
| Spec PR merged | Implementation plan on integration branch | **yes** — PR #2 `MERGED` into `develop` 2026-12-17T04:14:43Z, merge commit `440d459`; spec, feasibility, TDD and plan present on `origin/develop` |
| Coding-readiness at merge | Merged spec PR had `spec-lgtm` on head | **verified** — `gh pr view 2`: label `spec-lgtm` present; `headRefOid` `0099ee1` equals the commit of the APPROVED review (`0099ee15…`). The earlier review on `1d2abe8` is DISMISSED (superseded) |
| Board seed (read-only) | Wave issue(s) from plan §9 exist; TASK ids present in wave body | **seeded** — EPIC #3; W0 #4 … W7 #11, all listed by `gh api …/issues/3/sub_issues`; all on board "tarento-sdd-poc-0538 Board" (project 1; matches governance `project_board.name`). #4 status In Progress, others Todo. #4 body lists TASK-W0-01…07 |
| WorkManifest contract | `prayog/v1` §9 passes `scripts/workmanifest_contract.py` | **pass** — "WorkManifest contract passed." run with `--base-path .` (live-verify coverage cross-check included) |
| TASK exit proof | Every wave `TASK-*` has `exit.criteria` + `exit.proof` | **complete** — 7/7 tasks |
| Live-verification contract | P15 applies → `verification.live` + script under `live_verify_dir` + fixtures | **contract** — applicable: yes, mode smoke, command `.venv/bin/python -m tests.verify.verify_access`, covers `CAP-02`, `REQ-08` |
| Prove rungs (`CAP-*` / `J-*`) | Match plan/manifest live covers | **listed** — CAP-02 (no J rung in W0) |
| Fixture packs | Paths under `fixtures_dir` in FILE list / `fixtures[]` | **path** — `tests/fixtures/cap-02-access/identities.example.json` (FILE-W0-35, TASK-W0-06) |
| Human look-ats | `human_observations` when opaque | **N/A** — fully scriptable (exit code + PASS lines); no opaque sink |
| Plan source freshness | all upstream rows `CURRENT` | **current** — plan table rows all CURRENT; spec digest rows unchanged since `0bb4f2e` |
| Impact-map repo scope | revision and scope digest match canonical handoff | **match** — `projcat-meta` clone: `map_revision: 3`; `prd/INIT-PROJCAT-001.md` raw sha256 `dbb5484d…c789` == spec H1; last `prd/` commit is `a614c99` == G1 approved head. H2 scope digest `d358ec27…0fa2` is carried from the spec and the map revision is unchanged (not recomputed here) |
| `check_command` | resolved | **`make check`** — defined by `python-tooling.mdc`; Makefile created by TASK-W0-01 |
| `test_command` | resolved | **`make test`** — same; created by TASK-W0-01 |
| `verify_command` | live script under `live_verify_dir` when P15 applies | **`.venv/bin/python -m tests.verify.verify_access`** — not unit-only; created by TASK-W0-06 |
| `ground_command` | resolved or N/A with reason | **N/A** — no automated ground check in profile/`AGENTS.md`; `/ground-spec` falls back to manual `src/` + `tests/**` scan |
| Co-shipped live verify (P15) | FILE under `live_verify_dir` + pack under `fixtures_dir`; covers CAP/J | **path** — FILE-W0-34 `tests/verify/verify_access.py`, FILE-W0-35 pack; covers CAP-02 |
| Prior wave as-built row | `human_approved` | **N/A (W0)** — `as-built/implementation-status.md` has an empty table (greenfield) |
| Prior Ground Report exists | `Ground-Report-…-W{N-1}.md` | **N/A (W0)** |
| Plan PE sign-off (W0 only) | Implementation-Plan §0 marked complete | **complete** — `[x]` 2026-12-17, PRR `PRR_kwDOWVaPZ88AAAABfI-SLQ` on `1d2abe8`; TDD Accepted; ADR-001…005 Accepted |

**Gate verdict:** PASS

**Forge readiness (when seed / wave head absent):** seed present; wave head bound. One note for Forge: `feature/INIT-PROJCAT-001-w0-scaffold-edge` exists only locally (`git branch -a` shows no `origin/feature/…`). `commit_workspace` must create or publish the remote head when it runs — this skill did not and does not.

---

### Contracts consumed (from prior Ground Report)

W0 consumes no prior-wave contracts: `src/` and `tests/` do not exist (greenfield; as-built table empty).

| Assumed contract | Entry point | Input shape | Output shape | Source | Confirmed? |
|-----------------|-------------|-------------|--------------|--------|------------|
| none (first wave) | — | — | — | — | N/A |

**Unconfirmed contracts:**
- **Platform `AuthMiddleware` / `AuthConfig`** — plan TASK-W0-03 and TDD §3.7 call this the "platform" middleware, but its reference chassis (`python-fastapi-foundation`) is not in this repository. The only authority here is the contract text in `architecture.mdc` § JWT verification: RS256 public PEM from `JWT_PUBLIC_KEY_PATH`; sets `request.state.auth` with `user_id`, `tenant_id`, `role`; structured 401 with code `UNAUTHORIZED`; app fails fast if the key path is misconfigured; `public_paths` lists only mounted paths. W0 implements it from that text.
  → Risk before coding: no chassis source to diff against; follow the rule text literally.
- **TDD premise D-1** — that the org SSO issues RS256 JWTs verifiable with a static public key is unverified until the first task of W1. If false, W1 adds a token-verification adapter in `infra_services/` (no spec change).

---

### Must read

- [x] `AGENTS.md`
- [x] MDC rules (domain-filtered; read for this slice):
  - [x] `code-guidelines-index.mdc` — index / cross-project conventions (no emojis in code or logs)
  - [x] `python-tooling.mdc` — Poetry, `.venv`, black/ruff line length 100, pyright (`strict` for new service), import-linter layers, pre-commit local hooks, canonical Makefile targets
  - [x] `architecture.mdc` — thin `main.py`, `create_app()` composition root, package layout, `*_service` naming, JWT verification contract, middleware order
  - [x] `dependency-injection.mdc` — `injector`, `@inject` on `__init__`, settings via `get_instance()` (not injected, not bound), two-phase startup, `reset_container()` for tests
  - [x] `infra-services.mdc` — `BaseInfraService` lifecycle; session factory is a `Protocol`
  - [x] `database-migrations.mdc` — create script only; agent never runs `run_postgres_migration.sh`
  - [x] `logging-loguru.mdc` — `get_logger`, `setup_logging`, JSON in prod / text locally, kwargs not `{}` interpolation
  - [x] `fail-fast.mdc` — no silent fallbacks; fail at startup on bad key config
  - [x] `testing-verify-flows.mdc` — `config.yaml(.example)`, `_helpers/`, verify exit codes, unit/verify non-overlap
  - Read from this set but not re-listed above: none. **Skipped:** `repository-pattern.mdc` (no repositories in W0), `pydantic-schemas.mdc` / `strong-typing.mdc` / `http-api-conventions.mdc` (read at coding time for `AuthContext` and error-envelope models; no business DTOs or route contracts beyond `/health`), `python-imports.mdc` (top-of-file imports; DI lazy-import exception already in the DI rule), `spec-driven-development.mdc` (process rule covered by AGENTS.md).
- [x] ADRs (keyword-matched; all Accepted):
  - [x] ADR-004 (audit persistence) — W0-04's session factory must let a caller-supplied session span business + audit writes (REQ-37); W0 builds the session foundation only, no audit table
  - [x] ADR-003 (directory integration) — governs W1; W0 must not read directory state or call a directory (REQ-08's exited-employee case is W1). W0 proves token verification only
  - ADR-001, ADR-002, ADR-005 — not in W0 scope (tier projection, search, conflict marker)
- [x] Spec: `docs/specification/product/INIT-PROJCAT-001.md` (REQ-08, REQ-37, CAP-02) and `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` §3.7 (token verification), §9 D-1
- [x] Plan wave section / §9 WorkManifest: `docs/specification/reports/Implementation-Plan-INIT-PROJCAT-001.md` W0
- [x] Board wave issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4 — TASK list (projected from WorkManifest; not a second authority):
  - [ ] TASK-W0-01 — REQ-08 — depends_on: [] — files: `pyproject.toml`, `Makefile`, `pyrightconfig.json`, `.importlinter`, `.pre-commit-config.yaml`, `scripts/setup_dev.sh`, `.gitignore` (modify) — proof: `make check && make test` → exit 0; import-linter layer contract KEPT
  - [ ] TASK-W0-02 — REQ-08 — depends_on: [TASK-W0-01] — files: `src/main.py`, `src/app.py`, `src/configs/app_settings.py`, `src/logging/setup_logging.py`, `src/di/container.py` (see O-2), `src/exceptions/base_exceptions.py`, `src/api/health_routes.py`, `tests/unit/test_app_startup.py` — proof: `.venv/bin/pytest tests/unit/test_app_startup.py -q`
  - [ ] TASK-W0-03 — REQ-08 — depends_on: [TASK-W0-02] — files: `src/common/auth/auth_middleware.py`, `src/models/auth_models.py`, `tests/unit/auth/test_auth_middleware.py`, `src/app.py` (modify) — proof: `.venv/bin/pytest tests/unit/auth/test_auth_middleware.py -q`
  - [ ] TASK-W0-04 — REQ-37 — depends_on: [TASK-W0-01] — files: `src/infra_services/postgres_service.py`, `src/database/postgres/schema/base.py`, `postgres_migrations/env.py`, `alembic.ini`, `scripts/create_postgres_migration.sh`, `scripts/run_postgres_migration.sh`, `tests/unit/infra/test_postgres_service.py` — proof: `.venv/bin/pytest tests/unit/infra/test_postgres_service.py -q && make check`
  - [ ] TASK-W0-05 — REQ-08 — depends_on: [TASK-W0-02] — files: `.github/workflows/ci.yml` (modify), `tests/README.md`, `tests/config.yaml.example`, `tests/_helpers/{config,http_client,tokens,api_paths}.py` — proof (review): PE reviews ci.yml + README against `testing-verify-flows.mdc` / `python-tooling.mdc`
  - [ ] TASK-W0-06 — REQ-08 — depends_on: [TASK-W0-03, TASK-W0-05] — files: `tests/verify/verify_access.py`, `tests/fixtures/cap-02-access/identities.example.json` — proof: `.venv/bin/python -m tests.verify.verify_access` → exit 0, PASS for no-token and tampered-token; evidence `wave-accepted` on tip
  - [ ] TASK-W0-07 — REQ-08 — depends_on: [TASK-W0-06] — files: `docs/specification/as-built/Implementation-Status-INIT-PROJCAT-001.md`, `docs/specification/as-built/implementation-status.md` (modify), `README.md` (modify) — proof (review): docs match shipped behaviour; no row claims unbuilt behaviour

Wave-internal order from `depends_on`: 01 → {02, 04} → {03, 05} → 06 → 07 (03 needs 02; 05 needs 02; 06 needs 03 and 05).

---

### Governance alignment

- [x] Slice spec does not contradict any listed ADR (ADR-003/-004 constrain later waves; W0 touches neither directory nor audit tables)
- [x] Plan TASK MDC notes and ADR notes for this wave reviewed (TASK-W0-03 ADR note: TDD §3.7 / FF-06 — `user_id` only)
- [x] Every initiative ADR cited for this wave is **Accepted** in `docs/specification/adr/` (ADR-001…005 all `Status: Accepted`)

**Observations for `/loop-spec` (none blocks the gate):**

| ID | Observation | Handling |
|----|-------------|----------|
| O-1 | Branch is `…-w0-scaffold-edge`; plan/§9 TASK rows name `…-w0-scaffold-auth-edge`. Both match `feature/INIT-*-w0-*`; the actual bound head wins. | Informational. Use the bound head for `commit_workspace` / `wave-pr-action`. |
| O-2 | Plan lists `src/di/container.py`; `dependency-injection.mdc` specifies `src/di/dependency_container.py` (`configure_container`, `provide_service`, `initialize_all_services`, `_INFRA_SERVICE_TYPES`, `reset_container`) plus `src/di/modules/`. | Follow the rule filename and module split. Record the path difference in the wave's Wave-Execution notes; do not edit the plan. |
| O-3 | Lifespan opens the Postgres pool (`PostgresService.initialize` first in the infra tuple). Unit proofs for TASK-W0-02/-03 (`create_app()`, `/health`, 401 cases) must not need a live database. | Cover with a fake session factory / test container override and `reset_container()`; no live infra in `make test`. Live Postgres is only for the human-run verify (local-compose). |
| O-4 | `pyrightconfig.json` must start at `strict` (new service) and exclude `.venv` and `postgres_migrations`. Do not use `# type: ignore` / `Any` to pass. | Per `python-tooling.mdc`. |
| O-5 | W0 adds no ORM tables, so no revision file is generated. `scripts/create_postgres_migration.sh` is only created and proven executable + invoking `revision --autogenerate`. | Per `database-migrations.mdc`, do not run `run_postgres_migration.sh` and do not hand-write a revision. |
| O-6 | `AuthContext` carries `tenant_id` and `role` as optional; no code path may read them (TDD §3.7 single-tenant deviation). Assert this in the unit proof, and record the deviation in README and as-built (TASK-W0-07). | Per TDD §3.7. |
| O-7 | `tests/config.yaml` must be gitignored (TASK-W0-01 exit criterion); `.gitignore` already holds harness-managed lines — append only, do not alter the launchpad block. | Per `testing-verify-flows.mdc`. |
| O-8 | Evidence cells cite `Wave-Execution-INIT-PROJCAT-001-W0.md § TASK-W0-0x`; `/loop-spec` owns producing that artifact. | Informational. |

---

### Must update (in the same change as the code — via `/loop-spec`)

- [ ] Product spec — no change expected for W0 (CAP-02 / REQ-08 already specified; §3.7 deviation lives in the TDD, README and as-built)
- [ ] `as-built/implementation-status.md` — add index row pointing to `Implementation-Status-INIT-PROJCAT-001.md` and add the `## Testing harness` section (profile `as_built.harness_section`) (TASK-W0-07)
- [ ] `tests/README.md` — created in TASK-W0-05: setup, check, test, live verify command, identity classes, feature map row `CAP-02 → verify_access → tests/unit/auth`
- [ ] Unit verification scope — app startup + error envelope, auth middleware (no token / bad signature / expired / `user_id`-only), postgres service lifecycle and typed connection error (mocked dependencies)
- [ ] Live verification — co-shipped `tests/verify/verify_access.py` + `tests/fixtures/cap-02-access/identities.example.json` (CAP-02); human-run at `wave-acceptance`
- [ ] ADR — none (no Accepted ADR is superseded by W0)

---

### Must not

- [ ] Implement against spec wording that contradicts an Accepted ADR without first superseding that ADR
- [ ] Duplicate unit verification assertions in live smoke scripts (unit owns expired-token and `user_id`-only assertions; verify owns no-token and tampered-token against a running API)
- [ ] Assume a contract from a prior wave is correct without checking the Ground Report (n/a for W0; see Unconfirmed contracts)
- [ ] Read directory or token claims other than `user_id` for any decision; no `tenant_id`/`role` reads
- [ ] Run `run_postgres_migration.sh`, hand-write Alembic revisions, or call raw `alembic`
- [ ] Open a branch, commit, push, open a PR, apply labels, or create board issues from this skill

---

### Verification plan

| Layer | What it proves | Command (from plan / profile) |
|-------|----------------|-------------------------------|
| Static check | black, ruff, pyright (strict), import-linter layer contract | `make check` |
| Unit | App startup/health/error envelope; auth middleware 401 paths and `user_id`-only context; postgres session factory lifecycle (no external I/O) | `make test` (per task: `.venv/bin/pytest tests/unit/test_app_startup.py -q`, `…/auth/test_auth_middleware.py -q`, `…/infra/test_postgres_service.py -q`) |
| Live verify | CAP-02 edge on a running API: no token → 401 and tampered token → 401, no project fields in any denied body (human-run at `wave-acceptance`) | `.venv/bin/python -m tests.verify.verify_access` + `tests/fixtures/cap-02-access/identities.example.json`; covers CAP-02, REQ-08; no look-ats |
| Ground check | Assigned wave REQs satisfied; boundaries respected | N/A — no automated ground check defined; manual `src/` + `tests/**` scan at `/ground-spec` |

Live-verification intent (from plan, for the human run): environment local-compose (API + Postgres); prerequisites `make setup` done, app running locally with the test verification key configured, `tests/config.yaml` copied from the example; synthetic tokens only, no data read or written; cleanup none; **stop condition:** non-zero exit or any 2xx on an unauthenticated call → stop, do not start W1.

> `make check` / `make test` do not exist until TASK-W0-01 lands, so W0 is the only wave whose first task is proven by running the command once it exists (plan, command-contract note). Agent implements the verify script in `/loop-spec`; it does **not** run it as success.

### Human wave-acceptance (after loop-spec + Draft PR)

When coding is green, the human at checkpoint `wave-acceptance`:

- [ ] Run `.venv/bin/python -m tests.verify.verify_access` against the running API (local-compose) with the pack above
- [ ] Confirm no unauthenticated or tampered call returned 2xx or any project field
- [ ] Signal accept with GitHub label `wave-accepted` on the Draft PR tip — content skills do **not** apply labels
- [ ] Apply tip hygiene for any hotfixes before Pass-2 closeout
- [ ] Review the PE-reviewed tasks: TASK-W0-05 (ci.yml, `tests/README.md`) and TASK-W0-07 (as-built, README); confirm the plan's P13 waiver stance was already settled at spec merge

---

### Tracker / PR (read-only context)

- Initiative: INIT-PROJCAT-001
- Issue: #4 — https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4 (EPIC #3)
- Spec path: `docs/specification/product/INIT-PROJCAT-001.md`
- Verify command (human): `.venv/bin/python -m tests.verify.verify_access` (not `make test`)
- ADRs in scope: ADR-004 (session foundation), ADR-003 (non-goal in W0; governs W1)
- Wave head: bound by Forge/human context — `feature/INIT-PROJCAT-001-w0-scaffold-edge`

---

### Checklist publish readiness (on `pass` — fill handoff.forge commit_workspace)

| Field | Value |
|-------|-------|
| Workflow outcome | `pass` — gates satisfied, no blockers |
| Next | `loop-spec` (`skill`) — `external_action: false`, `human_checkpoint: false` |
| Forge (this hop) | `commit_workspace` **required** — publish `docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W0.md` to bound `head_ref` `feature/INIT-PROJCAT-001-w0-scaffold-edge` (remote head does not exist yet — see Forge readiness above) |
| Later | After `/loop-spec`, `wave-pr-action` opens the Draft PR (checklist + code already on tip) |

Recommend `/commit-workspace` after explicit authorization. Do not open the PR here.

---

### Merge order (if cross-module / cross-service)

N/A — single repository. Wave order is strictly linear W0 → W7; W0 has no upstream wave.

---

```yaml
handoff:
  contract: sdd-delivery/v2
  stage: pre-implement
  outcome: pass
  artifact:
    path: docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W0.md
  blockers: []
  signals:
    initiative: INIT-PROJCAT-001
    wave: W0
    board_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/4
    epic_issue: https://github.com/tarento-sdd-poc-0538/projcat-api/issues/3
    tasks:
      - TASK-W0-01
      - TASK-W0-02
      - TASK-W0-03
      - TASK-W0-04
      - TASK-W0-05
      - TASK-W0-06
      - TASK-W0-07
    commands:
      check_command: make check
      test_command: make test
      verify_command: .venv/bin/python -m tests.verify.verify_access
      ground_command: N/A
    live_verification:
      applicable: true
      covers: [CAP-02, REQ-08]
      fixtures: [tests/fixtures/cap-02-access/identities.example.json]
    workmanifest_contract: pass
    spec_pr_merge_commit: 440d45988b2d0101e4a54c56b93f19558e1a1a6c
    observations: [O-1, O-2, O-3, O-4, O-5, O-6, O-7, O-8]
    unconfirmed_contracts: [platform-auth-middleware-chassis, D-1]
  next_candidates:
    - loop-spec
  human_checkpoint: false
  external_action: false
  forge:
    action: commit_workspace
    head_ref: feature/INIT-PROJCAT-001-w0-scaffold-edge
    paths:
      - docs/specification/reports/Pre-Implement-INIT-PROJCAT-001-W0.md
    message: "docs(spec): add INIT-PROJCAT-001 W0 pre-implement checklist"
```
