#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for py in libraries/*/.venv/bin/python; do
  if [ -x "$py" ]; then
    exec "$py" serve.py "$@"
  fi
done
exec python3 serve.py "$@"
