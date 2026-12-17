# ADR-004 — Audit rows commit in the business transaction

| Field | Value |
|-------|-------|
| Status | Accepted |
| Initiative | INIT-PROJCAT-001 |
| Feasibility finding | FF-04 (`FF-*`) |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Source spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Source spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| product_constraints | `[REQ-37]` |
| changes_user_visible_behavior | `false` |
| spec_amendment_required | `false` |
| supersedes | none |
| superseded_by | none |
| Decision owner | @devendra-tarento (PE) |
| Approval evidence | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 (review PRR_kwDOWVaPZ88AAAABfI-SLQ, APPROVED, 2026-12-17T03:47:12Z, body: "it is ready") |
| Approved head | 1d2abe823595cdfcefa28cc447709df60b2be9fd |
| Lint evidence | adr_boundary_lint.py 2/2, PASS, sha256:93ac436eca8e52fb35b079d929e079e26346b00c86d0fd55eaaebe9c18943d27 |

## Product decisions excluded

See REQ-37. The list of audited events and entry content are owned by the requirement.

## Context

Audit entries (REQ-37) describe a state change and have a natural atomicity partner: the business write. `repository-pattern.mdc` places transaction boundaries in the business-service layer, using sessions from infra. The stack provides Postgres and no message bus.

## Options considered

| Option | Benefits | Costs / risks |
|--------|----------|---------------|
| A. Audit row inserted in the same Postgres transaction as the change; append-only enforced by database privileges | Atomic by construction; no new infrastructure; protection independent of application code | A failed audit insert rolls back the change |
| B. Outbox row in the business transaction, relayed to a separate audit store | Audit store can be isolated and scaled | Relay, store and ordering become new failure modes; read-your-audit delayed; no bus in the stack |

## Recommendation

Option A, binding REQ-37. A repository method inserts the audit entry using the caller-supplied session, so the business service commits both or neither. The application database role holds insert and select on the audit table and no update or delete; a trigger additionally rejects both.

## Consequences

- Positive: no window in which a change exists without its entry.
- Negative: audit table shares capacity and backup scope with business data.
- Negative: a privileged database operator can still alter rows; accepted for an internal tool.

## Revisit triggers

- A requirement for audit retention or access isolation from the operational database.
- Audit write volume affecting business write latency.

## Lifecycle — Accepted immutability and supersession

Once `Status: Accepted`, do not rewrite the accepted body in place. Change the decision with a new ADR that `supersedes` this one, set this ADR's `superseded_by` and status `Superseded`, and record owner, date and review evidence on both files.

## Acceptance finalization

Accepted 2026-12-17 on PE approval of head `1d2abe8` (see metadata). Lint evidence generated with `adr_boundary_lint.py --strict --print-evidence` and verifiable with `--verify-lint-evidence`.
