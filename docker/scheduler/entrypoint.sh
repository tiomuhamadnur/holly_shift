#!/bin/sh
set -e

python - <<'PY'
import os
import shlex

with open("/app/.env.cron", "w", encoding="utf-8") as handle:
    for key, value in sorted(os.environ.items()):
        if key.isidentifier():
            handle.write(f"export {key}={shlex.quote(value)}\n")
PY

chmod 0600 /app/.env.cron
exec cron -f
