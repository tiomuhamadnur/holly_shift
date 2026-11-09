"""Block until the configured PostgreSQL instance accepts connections."""
import os
import sys
import time

import psycopg

ATTEMPTS = 60
DELAY_SECONDS = 2


def main() -> int:
    params = {
        "dbname": os.environ.get("POSTGRES_DB", ""),
        "user": os.environ.get("POSTGRES_USER", "postgres"),
        "password": os.environ.get("POSTGRES_PASSWORD", ""),
        "host": os.environ.get("POSTGRES_HOST", "localhost"),
        "port": os.environ.get("POSTGRES_PORT", "5432"),
    }
    for attempt in range(1, ATTEMPTS + 1):
        try:
            psycopg.connect(**params).close()
            print(f"Database ready (attempt {attempt}).")
            return 0
        except psycopg.OperationalError as exc:
            print(f"Database not ready (attempt {attempt}): {exc}")
            time.sleep(DELAY_SECONDS)
    print("Database did not become ready in time.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
