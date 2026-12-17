# ADR-005 — Conflict marker is a per-aggregate version with If-Match

| Field | Value |
|-------|-------|
| Status | Draft |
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
| Decision owner | PE |
| Approval evidence | Pending |
| Approved head | Pending |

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

Pending PE review. On acceptance: set Status, Decision owner, Approval evidence, Approved head, and paste the `Lint evidence` line printed by `adr_boundary_lint.py --strict --print-evidence`.
