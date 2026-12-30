# Holly Shift

Internal web app for weekly shift rosters (3 shifts), daily jobs per shift,
material/tool readiness checklists, automatic carry-over of unfinished jobs,
and a room-display dashboard. Runs entirely on the internal network — no
external CDN, font, or API is used at runtime.

> **Current status:** Phase 0, Phase 1, and Phase 2 are complete (**216 tests passing**, `master` + `importer` coverage **94%**). Next up: **Phase 3 (Roster)**.

## Stack

Django 5.2 · PostgreSQL 17 · Redis 7 · HTMX · Alpine.js · Tailwind CSS 4 +
daisyUI 5 (standalone CLI) · openpyxl · Gunicorn + UvicornWorker · Docker Compose ·
pytest / pytest-django / ruff.

## Features Implemented

| Phase | Tag | Highlights |
|---|---|---|
| **P0 — Foundation** | `phase-0-done` | Split Django settings (`base`/`dev`/`prod`), Docker dev & prod stacks (Gunicorn, Nginx, scheduler cron), self-hosted Tailwind/daisyUI/Inter/JetBrains Mono/Lucide icons, dark-first design system (`/dev/ui/`), i18n skeleton (`id`/`en`), `/health/` endpoint, `graphify` knowledge graph. |
| **P1 — Accounts, RBAC, Audit, Settings** | `phase-1-done` | Custom `User` (username/email login, language, theme, compressed avatar), password policy & forced change, login rate limit/lockout, Role & Permission M2M matrix (21 permissions, 5 default roles), server-side permission checks, `AuditLog` with WIB filtering & safe CSV export, `SystemSetting` singleton. |
| **P2 — Master Data & Excel Importer** | `phase-2-done` | CRUD + soft-deactivate (`BR-12` inactive choice filtering, `PROTECT` integrity) for Personnel, Shifts (`S1`/`S2`/`S3`), Functional Locations (parent tree with cycle check), Equipment, Materials, Tools, and Job Templates (with inline materials/tools). Atomic Excel import framework (`template_version: v1`, `Petunjuk` sheet, row/MB limits, formula-injection sanitization, `xlsx`/`csv` error reports, `ImportBatch` history + audit) and sanitized Excel export for all masters. |

## Upcoming Roadmap

- **P3 — Roster** (active next): weekly grid (`personnel × 7 days`), bulk fill, copy previous week, per-shift quick edit, Excel import/export, "Jadwal Saya", optimistic locking.
- **P4 — Jobs, Carry-over & Handover**: daily jobs per shift, readiness checklist, automatic carry-over at shift end, photo attachments (compressed base64, separate table).
- **P5 — Realtime Dashboards**: room display (`1920×1080`, token-based GET-only) and supervisor monitor via Redis Pub/Sub + SSE with polling fallback.
- **P6 — Hardening & Go-live**: security review, deployment, UAT, Q1 2027 go-live.

## Quick start

Recommended (Docker Desktop must be running):

```bash
cp .env.dev.example .env
make dev          # http://127.0.0.1:8000
make migrate
make seed         # roles, default shifts (S1/S2/S3), and system settings
```

Local fallback without Docker (SQLite, dev only):

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_roles
python manage.py seed_shifts
python manage.py seed_settings
python manage.py runserver
```

> **Windows note:** If `make` is not installed, run the equivalent commands inside Docker (or your local `.venv`) directly. Use the `Makefile` as the reference.

## Key Routes

| Area | Path | Notes |
|---|---|---|
| Health | `/health/` | Readiness / liveness check |
| Auth & Profile | `/accounts/login/`, `/accounts/profile/` | Username or email login, theme & language per user |
| Admin (Users / Roles) | `/accounts/users/`, `/accounts/roles/` | RBAC management |
| Audit & Settings | `/audit/`, `/settings/` | Activity log & `SystemSetting` (Super Admin) |
| Master Data | `/master/` | Personnel, Shifts, Functional Locations, Equipment, Materials, Tools, Job Templates |
| Excel Import / Export | `/import/master/`, `/import/history/` | Template download, atomic upload, sanitized export, batch history & error reports |
| UI Component Catalog | `/dev/ui/` | `DEBUG=True` only |

## Commands

| Command | Purpose |
|---|---|
| `make dev` / `make prod` | start dev / production stack |
| `make test` | pytest with coverage |
| `make check` | ruff + tests + migration check + i18n check |
| `make migrate` / `make seed` | migrate / seed roles, shifts, and settings |
| `make css` | rebuild `static/css/app.css` with the standalone Tailwind CLI |
| `make backup` | `pg_dump` with rotation |
| `make audit` | `pip-audit` |

## Layout

```
config/       settings (base/dev/prod), ASGI/WSGI, root URLs
apps/         accounts, master, roster, jobs, importer, dashboard, audit, core
templates/    base layout and per-app templates
static/       committed CSS, self-hosted fonts, Lucide sprite, JS
docker/       Dockerfile, nginx, scheduler cron
docs/         BRD and security checklist
tests/        pytest suite (216 tests passing)
```

## Documentation

- `docs/BRD.md` — requirements (source of truth for WHAT)
- `PROGRESS.md` — current state, task breakdown, decisions, open items (WHERE)
- `AGENTS.md` — working rules and conventions (HOW)
- `.opencode/skills/` — project skills for Django, UI, testing, Excel, domain
- `graphify-out/` — code knowledge graph (`graphify query "..."`)
