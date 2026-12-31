#!/usr/bin/env bash
set -euo pipefail

uv run pytest --cov=app
uv run ruff check .
uv run mypy
