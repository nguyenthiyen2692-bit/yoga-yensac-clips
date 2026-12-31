#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
REQ="${ROOT}/../requirements-workflow.txt"
if command -v uv >/dev/null 2>&1 && [[ -f "$REQ" ]]; then
  exec uv run --with-requirements "$REQ" python3 "$@"
fi
exec python3 "$@"