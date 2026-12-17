# ADR-005 — Conflict marker is a per-aggregate version with If-Match

| Field | Value |
|-------|-------|
| Status | Accepted |
| Initiative | INIT-PROJCAT-001 |
| Feasibility finding | FF-05 (`FF-*`) |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Source spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Source spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| product_constraints | `[REQ-36]` |
| changes_user_visible_behavior | `false` |
| spec_amendment_required | `false` |
| supersedes | none |
| superseded_by | none |
| Decision owner | @devendra-tarento (PE) |
| Approval evidence | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 (review PRR_kwDOWVaPZ88AAAABfI-SLQ, APPROVED, 2026-12-17T03:47:12Z, body: "it is ready") |
| Approved head | 1d2abe823595cdfcefa28cc447709df60b2be9fd |
| Lint evidence | adr_boundary_lint.py 2/2, PASS, sha256:b00114f054b75edb84464e9a4ce077f53a808a312b33999164e6f55f318bab98 |

## Product decisions excluded

See REQ-36. Which user actions surface a conflict message is owned by the web client specification.

## Context

The conflict marker (REQ-36) crosses the service boundary: it appears in read responses and write requests of CTR-01 and is consumed by projcat-web. A later change to its shape is a breaking contract change. `http-api-conventions.mdc` keeps business fields in JSON bodies; a concurrency token is metadata, not a business field. The service has no session concept beyond a verified token per request.

## Options considered

| Option | Benefits | Costs / risks |
|--------|----------|---------------|
| A. Integer version per project aggregate, returned on read, echoed on write via `If-Match`, compared in the UPDATE predicate | Exact; no clock dependency; standard HTTP semantics | Every writer must carry the value |
| B. Compare last-edited timestamps | No new column | Resolution and clock-skew ties permit silent overwrites; timestamps are already a different concern |
| C. Pessimistic row locks held during an edit | Prevents the conflict up front | Requires lock leases, expiry and release handling across stateless requests; abandoned locks block others |

## Recommendation

Option A, binding REQ-36. A `version` integer on the project aggregate increments inside every committed write to it. Reads return it as an `ETag`; writes require `If-Match`. The repository applies the update with `WHERE version = :expected` and signals zero rows matched as a typed conflict error. The API edge maps a mismatch to 412 and a missing header to 428, both with the standard error envelope and a stable code. The field is added to CTR-01 as additive.

## Consequences

- Positive: deterministic detection with one extra column and one predicate.
- Negative: clients must retain the marker between read and write.
- Negative: child records edited through the parent aggregate share its version, widening the conflict surface.

## Revisit triggers

- Child collections become independently edited at high frequency.
- A non-HTTP writer of the same aggregate is introduced.

## Lifecycle — Accepted immutability and supersession

Once `Status: Accepted`, do not rewrite the accepted body in place. Change the decision with a new ADR that `supersedes` this one, set this ADR's `superseded_by` and status `Superseded`, and record owner, date and review evidence on both files.

## Acceptance finalization

Accepted 2026-12-17 on PE approval of head `1d2abe8` (see metadata). Lint evidence generated with `adr_boundary_lint.py --strict --print-evidence` and verifiable with `--verify-lint-evidence`.
