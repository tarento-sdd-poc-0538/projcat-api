#!/usr/bin/env bash
# Create an Alembic revision from the registered ORM metadata (autogenerate).
# Applying revisions is human-owned: see scripts/run_postgres_migration.sh.
set -euo pipefail

if [ "$#" -ne 1 ] || [ -z "$1" ]; then
  echo "usage: $0 \"revision description\"" >&2
  exit 2
fi

cd "$(dirname "$0")/.."
ALEMBIC=.venv/bin/alembic

# Autogenerate diffs are only correct when the database is at head.
if [ -n "$($ALEMBIC heads)" ] && ! $ALEMBIC current | grep -q "(head)"; then
  echo "database is not at head: apply pending revisions first (scripts/run_postgres_migration.sh head)" >&2
  exit 1
fi

$ALEMBIC revision --autogenerate -m "$1"
