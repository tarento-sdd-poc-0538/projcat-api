# ADR-002 — Tier-safe search is a per-caller Postgres query

| Field | Value |
|-------|-------|
| Status | Accepted |
| Initiative | INIT-PROJCAT-001 |
| Feasibility finding | FF-02 (`FF-*`) |
| Technical review | `docs/specification/reports/Technical-Review-INIT-PROJCAT-001.md` |
| Source spec | `docs/specification/product/INIT-PROJCAT-001.md` |
| Source spec digest | `sha256:e50916ef7feb6945d7fb0c465c7fba640f32162bd4a2c2a334b26f94909d4779` |
| product_constraints | `[REQ-15, REQ-16, REQ-23]` |
| changes_user_visible_behavior | `false` |
| spec_amendment_required | `false` |
| supersedes | none |
| superseded_by | none |
| Decision owner | @devendra-tarento (PE) |
| Approval evidence | https://github.com/tarento-sdd-poc-0538/projcat-api/pull/2 (review PRR_kwDOWVaPZ88AAAABfI-SLQ, APPROVED, 2026-12-17T03:47:12Z, body: "it is ready") |
| Approved head | 1d2abe823595cdfcefa28cc447709df60b2be9fd |
| Lint evidence | adr_boundary_lint.py 2/2, PASS, sha256:75f085b0af1593632e242dcc9d767204aad1c3fc6a36b59ec91cbd37f1a40b62 |

## Product decisions excluded

See REQ-15, REQ-16, REQ-23. The meaning of filter combination and date matching is owned by REQ-15, not here.

## Context

Search (REQ-15, REQ-16) is a second read path that must reuse the field-shaping decision of ADR-001. Its expected data volume is small (ten thousand rows). Repositories in this stack are Postgres-backed (`repository-pattern.mdc`); no search engine exists in the platform stack today. Tier assignment of each field comes from the model hierarchy chosen in ADR-001.

## Options considered

| Option | Benefits | Costs / risks |
|--------|----------|---------------|
| A. Postgres full-text and trigram query composed per caller from the entitlement join, over per-tier generated search columns | One store, one transaction snapshot; counts and facets derive from the same visible set; no sync | Query composition is intricate; GIN indexes on three columns |
| B. External search engine, hits post-filtered in the service | Rich ranking | Counts, facets and timing computed before filtering; second authority to keep in sync; new infra component |
| C. Separate denormalised search documents per tier | Simple per-tier queries | Write amplification and drift between documents and source rows; no benefit at this row count |

## Recommendation

Option A, binding REQ-16 and REQ-23. Each tier gets a generated tsvector column and a trigram index covering only that tier's fields. The search repository joins entitlement per row and matches against the vector for the caller's tier for that row, Totals and facets are aggregates over the already-entitled row set, and any text excerpt is derived from the ADR-001 response type.

## Consequences

- Positive: aggregates share the entitlement join with matching; no new infrastructure.
- Negative: ranking is limited to Postgres capabilities.
- Negative: changing a field's tier means regenerating its search column in a migration.

## Revisit triggers

- Seeded load run misses the latency target after index tuning.
- Row count exceeds an order of magnitude beyond the stated capacity.

## Lifecycle — Accepted immutability and supersession

Once `Status: Accepted`, do not rewrite the accepted body in place. Change the decision with a new ADR that `supersedes` this one, set this ADR's `superseded_by` and status `Superseded`, and record owner, date and review evidence on both files.

## Acceptance finalization

Accepted 2026-12-17 on PE approval of head `1d2abe8` (see metadata). Lint evidence generated with `adr_boundary_lint.py --strict --print-evidence` and verifiable with `--verify-lint-evidence`.
