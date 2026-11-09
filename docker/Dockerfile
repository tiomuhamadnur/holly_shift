# syntax=docker/dockerfile:1

FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 tzdata \
    && rm -rf /var/lib/apt/lists/*
COPY requirements/ requirements/
RUN pip install -r requirements/base.txt

FROM base AS dev
ENV DJANGO_SETTINGS_MODULE=config.settings.dev
RUN pip install -r requirements/dev.txt
COPY . .
RUN useradd --create-home --uid 1000 app \
    && chown -R app:app /app \
    && chmod +x /app/docker/entrypoint.sh
USER app
EXPOSE 8000
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

FROM base AS prod
ENV DJANGO_SETTINGS_MODULE=config.settings.prod
COPY . .
RUN useradd --create-home --uid 1000 app \
    && chown -R app:app /app \
    && mkdir -p /app/staticfiles /app/media \
    && chown -R app:app /app/staticfiles /app/media \
    && chmod +x /app/docker/entrypoint.sh
USER app
EXPOSE 8000
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["sh", "-c", "gunicorn config.asgi:application -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --workers ${GUNICORN_WORKERS:-3} --timeout 60"]

FROM base AS scheduler
ENV DJANGO_SETTINGS_MODULE=config.settings.prod
RUN apt-get update \
    && apt-get install -y --no-install-recommends cron \
    && rm -rf /var/lib/apt/lists/*
COPY . .
RUN chmod +x /app/docker/scheduler/entrypoint.sh \
    && cp /app/docker/scheduler/crontab /etc/cron.d/holly \
    && chmod 0644 /etc/cron.d/holly
ENTRYPOINT ["/app/docker/scheduler/entrypoint.sh"]
