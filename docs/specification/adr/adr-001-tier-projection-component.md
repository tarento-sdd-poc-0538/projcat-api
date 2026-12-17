# ADR-001 — Tier projection is one business-service component

| Field | Value |
|-------|-------|
| Status | Accepted |
| Initiative | INIT-PROJCAT-001 |
| Feasibility finding | FF-01 (`FF-*`) |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Source spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Source spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| product_constraints | `[REQ-06, REQ-07, REQ-16, REQ-23, REQ-24]` |
| changes_user_visible_behavior | `false` |
| spec_amendment_required | `false` |
| supersedes | none |
| superseded_by | none |
| Decision owner | @devendra-tarento (PE) |
| Approval evidence | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 (review PRR_kwDOWVaPZ88AAAABfI-SLQ, APPROVED, 2026-12-17T03:47:12Z, body: "it is ready") |
| Approved head | 1d2abe823595cdfcefa28cc447709df60b2be9fd |
| Lint evidence | adr_boundary_lint.py 2/2, PASS, sha256:42bedea393e376642667df8e72338314c7791ed1b3ea2fab0938847bb2549b30 |

## Product decisions excluded

See REQ-06, REQ-23. Tier placement of the masked-client identifier is PM-1 in the TDD, not decided here.

## Context

The service is greenfield (no `src/`); layering is fixed by `architecture.mdc` and `repository-pattern.mdc`: routers call business services, repositories return Pydantic models. All read paths (REQ-06, REQ-16) need one field-shaping step. Independent implementers could place it in route handlers, in SQL, or in one shared component. A single omission in the first two is silent and survives review, so the choice decides whether correctness is structural or by discipline.

## Options considered

| Option | Benefits | Costs / risks |
|--------|----------|---------------|
| A. One projection component in `business_services/`, emitting distinct per-tier response types | Absence is structural; one place to test and audit; import-linter can forbid routes from touching full-detail models | Mapping step on every read |
| B. Filtering inside each route handler | No extra component | Per-endpoint discipline; every new route is a new leak opportunity |
| C. Database column views per tier | Enforcement close to data | Visibility varies per project and per caller, which static views cannot express without session-variable plumbing; splits policy across SQL and Python. Listed for completeness; effectively foreclosed |

## Recommendation

Option A, binding REQ-06 and REQ-23. Repositories return full-detail models; a `TierProjectionService` resolves the caller's tier per project and constructs exactly one of three response models (`Basic`, `Team`, `Commercial`, each extending the previous). Field-to-tier assignment lives in those class definitions only. Routes are typed to return the tier union and may not import full-detail models (import-linter contract). A unit test enumerates registered routes and fails when a project-returning route does not pass through the projection.

## Consequences

- Positive: new fields must pick a tier at definition time; one choke point to test and log denials from.
- Negative: every list and search hit pays a mapping cost; search must hand its hits to the same component (see ADR-002).
- Negative: a per-field configurable matrix would require reworking the model hierarchy.

## Revisit triggers

- Profiling shows projection dominating list latency.
- A requirement introduces field-level (not tier-level) visibility.

## Lifecycle — Accepted immutability and supersession

Once `Status: Accepted`, do not rewrite the accepted body in place. Change the decision with a new ADR that `supersedes` this one, set this ADR's `superseded_by` and status `Superseded`, and record owner, date and review evidence on both files.

## Acceptance finalization

Accepted 2026-12-17 on PE approval of head `1d2abe8` (see metadata). Lint evidence generated with `adr_boundary_lint.py --strict --print-evidence` and verifiable with `--verify-lint-evidence`.
