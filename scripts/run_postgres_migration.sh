#!/usr/bin/env bash
# Apply or roll back Alembic revisions. Human-owned: agents must not run this script.
set -euo pipefail

if [ "$#" -ne 1 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "usage: $0 head | +1 | -1" >&2
  exit 2
fi

cd "$(dirname "$0")/.."
ALEMBIC=.venv/bin/alembic

case "$1" in
  head|+1) $ALEMBIC upgrade "$1" ;;
  -1) $ALEMBIC downgrade -1 ;;
  *) echo "unsupported target: $1 (use head, +1 or -1)" >&2; exit 2 ;;
esac
