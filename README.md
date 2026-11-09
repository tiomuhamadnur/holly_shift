# Holly Shift

Internal web app for weekly shift rosters, daily jobs per shift, material/tool
readiness checklists, automatic carry-over, and a room-display dashboard.
Runs entirely on the internal network; no external CDN, font, or API is used at
runtime.

## Stack

Django 5.2 · PostgreSQL 17 · Redis 7 · HTMX · Alpine.js · Tailwind CSS 4 +
daisyUI 5 (standalone CLI) · Gunicorn + UvicornWorker · Docker Compose ·
pytest / pytest-django / ruff.

## Quick start

Recommended (Docker Desktop must be running):

```bash
cp .env.dev.example .env
make dev          # http://127.0.0.1:8000
make migrate
make seed         # roles and default system settings
```

Local fallback without Docker (SQLite, dev only):

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_roles
python manage.py seed_settings
python manage.py runserver
```

## Commands

| Command | Purpose |
|---|---|
| `make dev` / `make prod` | start dev / production stack |
| `make test` | pytest with coverage |
| `make check` | ruff + tests + migration check + i18n check |
| `make migrate` / `make seed` | migrate / seed roles and settings |
| `make css` | rebuild `static/css/app.css` with the standalone Tailwind CLI |
| `make backup` | `pg_dump` with rotation |
| `make audit` | `pip-audit` |

On Windows without `make`, run the equivalent commands directly; the Makefile
is the reference.

## Layout

```
config/       settings (base/dev/prod), ASGI/WSGI, root URLs
apps/         accounts, master, roster, jobs, importer, dashboard, audit, core
templates/    base layout and per-app templates
static/       committed CSS, self-hosted fonts, Lucide sprite, JS
docker/       Dockerfile, nginx, scheduler cron
docs/         BRD and security checklist
tests/        pytest suite
```

## Documentation

- `docs/BRD.md` — requirements (source of truth for WHAT)
- `PROGRESS.md` — current state, tasks, decisions (source of truth for WHERE)
- `AGENTS.md` — working rules and conventions (HOW)
- `.opencode/skills/` — project skills for Django, UI, testing, Excel, domain
- `graphify-out/` — code knowledge graph (`graphify query "..."`)

## Status

Phase 0 (foundation, Docker, design system, graphify) and Phase 1 (accounts,
RBAC, audit, settings) are complete. Business modules start in Phase 2.
