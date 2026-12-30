# As-Built: projcat-api

Live vs deferred, verification per feature. Update in the same PR as behavior changes.

| Capability | Status | Verification |
|---|---|---|
| INIT-PROJCAT-001 W0–W1 — scaffold and authenticated edge; identity, entitlement, tier projection and audit foundation | W0 merged (PR #12, human-accepted). W1 human-accepted (PR #13 tip `30810b4`, `wave-accepted`), unit proof green, grounded; not yet merged. Migration apply is a human step | [Implementation-Status-INIT-PROJCAT-001.md](Implementation-Status-INIT-PROJCAT-001.md) |

## Testing harness

| Layer | Command | In CI |
|-------|---------|-------|
| Static check | `make check` | yes |
| Unit | `make test` | yes |
| Live verify (human-run) | `.venv/bin/python -m tests.verify.verify_access` | no |

See [`tests/README.md`](../../../tests/README.md) for setup, config and identity classes.
