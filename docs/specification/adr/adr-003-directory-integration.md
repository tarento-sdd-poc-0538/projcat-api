# ADR-003 — Directory state is read live per request, never synced

| Field | Value |
|-------|-------|
| Status | Accepted |
| Initiative | INIT-PROJCAT-001 |
| Feasibility finding | FF-03 (`FF-*`) |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Source spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Source spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| product_constraints | `[REQ-07, REQ-08, REQ-33, REQ-34]` |
| changes_user_visible_behavior | `false` |
| spec_amendment_required | `false` |
| supersedes | none |
| superseded_by | none |
| Decision owner | @devendra-tarento (PE) |
| Approval evidence | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 (review PRR_kwDOWVaPZ88AAAABfI-SLQ, APPROVED, 2026-12-17T03:47:12Z, body: "it is ready") |
| Approved head | 1d2abe823595cdfcefa28cc447709df60b2be9fd |
| Lint evidence | adr_boundary_lint.py 2/2, PASS, sha256:aba58cfe63eac1dcd4e5809ece2e6a0387bee7e3f26f47dfdac62c921dd2a285 |

## Product decisions excluded

See REQ-08, REQ-33, REQ-34. Wording of the freshness semantics is owned by those requirements.

## Context

Employment and group state (REQ-08, REQ-33) is owned by the directory. Assumptions A-1 and A-9 about its interface and latency are unverified, and one consumer (REQ-34) needs the data for many people at once. `infra-services.mdc` places outbound clients in `infra_services/` with an explicit lifecycle; `fail-fast.mdc` rules out silent fallbacks; failure handling is a TDD matter (§6).

## Options considered

| Option | Benefits | Costs / risks |
|--------|----------|---------------|
| A. Live lookup per request; batched lookup for aggregate views; request-scoped memoisation only | No second source of truth | Directory latency and availability sit on the request path |
| B. Short-lived cross-request cache with bounded staleness | Lower latency, resilient to blips | Introduces a staleness window; adopting it would need a spec wording change |
| C. Local replica of directory data refreshed on a schedule | Fast, offline-tolerant, trivially bulk | Local copy becomes an authority that can lag; sync job and its failure modes |

## Recommendation

Option A, binding REQ-07, REQ-08 and REQ-34. A `DirectoryClientService` in `infra_services/` exposes `resolve_caller` (employment status and admin-group flag) and `resolve_many` (batch employment status for aggregate views). Results are memoised for the lifetime of one request only. Failure handling and the A-1/A-9 verification task are recorded in the TDD (§6, §9 row D-1).

## Consequences

- Positive: no sync job and no local authority to reconcile.
- Negative: directory outage is a full service outage; directory latency adds to every call.
- Negative: aggregate views issue one batched call, or several single calls if no batch interface exists.

## Revisit triggers

- Directory p95 latency consumes a material share of the request budget.
- Verification (TDD D-1) shows per-request lookup cannot meet the latency budget, forcing option B or C.

## Lifecycle — Accepted immutability and supersession

Once `Status: Accepted`, do not rewrite the accepted body in place. Change the decision with a new ADR that `supersedes` this one, set this ADR's `superseded_by` and status `Superseded`, and record owner, date and review evidence on both files.

## Acceptance finalization

Accepted 2026-12-17 on PE approval of head `1d2abe8` (see metadata). Lint evidence generated with `adr_boundary_lint.py --strict --print-evidence` and verifiable with `--verify-lint-evidence`.
