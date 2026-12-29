# As-Built: projcat-api

Live vs deferred, verification per feature. Update in the same PR as behavior changes.

| Capability | Status | Verification |
|---|---|---|
| INIT-PROJCAT-001 W0 — scaffold, toolchain, authenticated edge | Built; human-accepted (`wave-accepted`); awaiting `wave-signoff` merge | [Implementation-Status-INIT-PROJCAT-001.md](Implementation-Status-INIT-PROJCAT-001.md) |

## Testing harness

| Layer | Command | In CI |
|-------|---------|-------|
| Static check | `make check` | yes |
| Unit | `make test` | yes |
| Live verify (human-run) | `.venv/bin/python -m tests.verify.verify_access` | no |

See [`tests/README.md`](../../../tests/README.md) for setup, config and identity classes.
