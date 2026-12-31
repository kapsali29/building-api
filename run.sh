#!/usr/bin/env bash
set -euo pipefail

mkdir -p storage
docker compose up --build
