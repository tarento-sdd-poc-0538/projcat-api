#!/usr/bin/env bash
set -euo pipefail

command -v python3.12 >/dev/null || { echo "python3.12 required"; exit 1; }

python3.12 -m venv .venv
.venv/bin/pip install --upgrade pip poetry
POETRY_VIRTUALENVS_IN_PROJECT=1 .venv/bin/poetry env use .venv/bin/python
.venv/bin/poetry install --with dev

for tool in black ruff pyright pytest; do
  test -x ".venv/bin/$tool" || { echo "missing $tool"; exit 1; }
done

.venv/bin/pre-commit install
