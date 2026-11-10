#!/bin/sh
set -e

if [ -n "$POSTGRES_DB" ]; then
    echo "Waiting for database..."
    python /app/docker/wait_for_db.py
fi

python manage.py migrate --noinput
python manage.py seed_roles
python manage.py seed_settings
python manage.py seed_shifts

if [ "$DJANGO_SETTINGS_MODULE" = "config.settings.prod" ]; then
    python manage.py collectstatic --noinput
fi

exec "$@"
