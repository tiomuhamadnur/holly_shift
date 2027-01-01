# Holly Shift

Internal web application for **weekly shift rosters**, **daily shift jobs**, **material/tool readiness checklists**, **automatic carry-over of unfinished jobs**, and **realtime supervisor & room-display dashboards**.

Runs **100% on the internal network (offline at runtime)** — zero external CDN, font, icon, or API requests. All assets (Tailwind CSS, daisyUI, Inter & JetBrains Mono fonts, Lucide icons, DataTables) are self-hosted and committed.

> **Current status:** **Phase 0 – Phase 5 complete** (tags `phase-0-done` through `phase-5-done`), including UI/UX overhaul (DataTables server-side, searchable selects, WIB live clock), Team management, unified Roster Planner & Calendar, and dynamic Room Display. **Next up:** Phase 6 (Hardening, Deploy, UAT, Go-Live).

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12 · Django 5.2 · Gunicorn + UvicornWorker (ASGI) |
| Database & Cache | PostgreSQL 17 (`timestamptz`, `Asia/Jakarta` / WIB) · Redis 7 (Pub/Sub for SSE) |
| Frontend | HTMX · Alpine.js · Tailwind CSS 4 + daisyUI 5 (standalone CLI) · DataTables 2.3.4 (self-hosted, server-side) |
| Assets | Inter & JetBrains Mono fonts · Lucide SVG sprite (100% self-hosted) |
| Data / Import | `openpyxl` (atomic Excel import/export with formula-injection sanitization) |
| Infra | Docker Compose (dev hot-reload & prod with Nginx + Debian `cron` scheduler) |
| Quality | `pytest` · `pytest-django` · `factory_boy` · `ruff` · `pip-audit` |

---

## Features Implemented

| Phase / Track | Tag | Highlights |
|---|---|---|
| **P0 — Foundation** | `phase-0-done` | Split settings (`base`/`dev`/`prod`), Docker dev & prod stacks (Gunicorn+Uvicorn, Nginx, scheduler cron), self-hosted Tailwind/daisyUI/fonts/Lucide, dark-first design system (`holly` & `holly-light` themes), i18n skeleton (`id`/`en`), `/health/` endpoint, `graphify` knowledge graph. |
| **P1 — Accounts, RBAC, Audit, Settings** | `phase-1-done` | Custom `User` (username/email login, per-user language & theme, compressed avatar), password policy & forced change, login rate-limit/lockout, Role ↔ Permission M2M matrix (server-side codename checks), Super Admin floor protection, `AuditLog` with WIB filtering & safe CSV export, `SystemSetting` singleton. |
| **P2 — Master Data & Excel Importer** | `phase-2-done` | CRUD + soft-deactivate (`BR-12` active filtering, `PROTECT` integrity) for Personnel, Shifts, Functional Locations (optional hierarchy with cycle check), Equipment, Materials, Tools, and Job Templates (inline materials/tools). Atomic Excel import (`template_version: v1`, `Petunjuk` sheet, row/MB limits, formula-injection sanitization, `xlsx`/`csv` error reports, `ImportBatch` history + audit) and sanitized Excel export. |
| **P3 — Roster** | `phase-3-done` | `RosterEntry` with optimistic locking, unified **Roster Planner** (`/roster/`) with **Weekly by Personnel** (team-grouped collapsible rows) and **Daily by Shift** (4 shift cards, add/remove/replace, collapsible OFF/Unassigned), read-only **Roster Calendar** (`/roster/calendar/`), **My Schedule** (`/roster/my/`), bulk fill, copy previous week, Excel import/export, and `Team` assignment (`assign_team_to_shift`). |
| **P4 — Jobs, Carry-over & Handover** | `phase-4-done` | Daily/weekly job planning, status machine (`Not Started`, `In Progress`, `Completed`, `Pending`, `Cancelled`), material/tools readiness checklist, reason requirement for Pending/Cancelled, compressed base64 photo attachments (max 3, separate table), out-of-roster warning (`BR-10`), idempotent automatic carry-over command (`carry_over`) + `JobCarryOver`, handover notes, Pending backlog reactivation, Excel 3-sheet import. |
| **UI/UX Overhaul (RUI)** | — | Custom favicon & developer footer, live WIB header clock, collapsible sidebar, self-hosted searchable select/multi-select chips, profile dropdown + CSRF sign-out modal, custom tooltips, English job status labels, **server-side DataTables 2.3.4** across list views, `Asia/Jakarta` timezone standardization (`DEC-23`). |
| **P5 — Realtime Dashboards** | `phase-5-done` | Aggregation service (bounded 8 queries, no N+1), **Supervisor Dashboard** (KPIs, date/shift filters, job drill-down, Redis Pub/Sub → SSE with HTMX polling fallback), **Room Display** (`1920×1080` dynamic multi-shift board), public/token access mode (`BR-15` minimal data), token rotate/revoke, CSP `frame-ancestors` allowlist for Zabbix iframe embed. |

### Next Roadmap

- **P6 — Hardening, Deploy, UAT, Go-Live**: security checklist + `pip-audit` + review of `accounts`/`importer`, retention command (`apply_retention`), `backup.sh`/`restore.sh` + restore drill, internal HTTPS production deploy, kiosk mini-PC setup, 15-scenario UAT, user/admin runbooks, and `v1.0.0` go-live.

---

## Core Domain Rules

- **Shifts (configurable from Master Data, not hardcoded):**
  - `S1` (Morning): `06:00–15:00`
  - `S2` (Afternoon): `14:00–23:00`
  - `S3` (Night): `22:00–07:00` (spans midnight; belongs to the operational day it started)
  - `OH` (Office Hour): `08:00–17:00`
- **Operational day & timezone:** Starts at Shift 1. Django and PostgreSQL store `timestamptz` and operate in `Asia/Jakarta` (WIB).
- **Carry-over at shift end:** `Not Started` / `In Progress` automatically carry over to the next shift (`Terbawa`). `Pending` / `Cancelled` / `Completed` stay. `Pending` and `Cancelled` require a reason.
- **Completion formula:** `Completed ÷ (all scheduled − Cancelled)`.
- **Excel import is atomic:** Any validation error rejects the whole file and outputs a downloadable error report (row, column, reason).
- **Room display privacy (`BR-15`):** Only minimal operational data is exposed (shift, personnel names on room display, job number/title/status/carry count). No descriptions, private reasons, or photo payloads.

---

## Key Routes

| Area | URL | Access / Notes |
|---|---|---|
| Home / Health | `/` · `/health/` | Overview & readiness/liveness check |
| Auth & Profile | `/accounts/login/` · `/accounts/profile/` | Username/email login, per-user language & theme |
| Users & Roles | `/accounts/users/` · `/accounts/roles/` | RBAC management (server-side DataTables) |
| Audit & Settings | `/audit/` · `/settings/` | Activity log (WIB) & `SystemSetting` singleton |
| Master Data | `/master/` | Personnel, Teams, Shifts, Functional Locations, Equipment, Materials, Tools, Job Templates |
| Roster Planner | `/roster/` | Tabs: **Weekly by Personnel** (team groups) & **Daily by Shift** |
| Roster Calendar | `/roster/calendar/` | Read-only 7-day × shift matrix with multi-filters |
| My Schedule | `/roster/my/` | Logged-in user's personal schedule |
| Jobs | `/jobs/` | Daily/weekly job board, detail, checklist, status updates, Pending backlog |
| Excel Import / Export | `/import/master/` · `/import/history/` | Template download, atomic upload, sanitized export, batch history |
| Supervisor Dashboard | `/dashboard/supervisor/` | Requires `dashboard.monitor`; supports `?date=YYYY-MM-DD&shift=S1` |
| Supervisor Realtime | `/dashboard/supervisor/stream/` · `/dashboard/supervisor/partial/` | SSE stream (Redis Pub/Sub) & HTMX polling fallback |
| Room Display (TV) | `/dashboard/display/` · `/display/` | `1920×1080` read-only wallboard; supports `?token=<display_token>` in public mode |
| Summary JSON API | `/dashboard/api/summary/` · `/api/public/summary/` | Full (auth) & minimal public/Zabbix embed JSON summaries |
| UI Component Catalog | `/dev/ui/` | `DEBUG=True` only |

---

## Using the Dashboards

### 1. Supervisor Dashboard (`/dashboard/supervisor/`)
- Requires login and the **`dashboard.monitor`** permission.
- Filter by operational date (`?date=YYYY-MM-DD`) and shift (`?shift=S1|S2|S3|OH`). Defaults to today and the active shift(s).
- Click any job row to drill down into job details.
- Auto-updates via SSE with automatic polling fallback using `dashboard_refresh_seconds` from `/settings/`.

### 2. Room Display (`/dashboard/display/` or `/display/`)
Designed for non-interactive 1920×1080 wall monitors / kiosks:
- **Shows ALL shifts on the current operational day** — every shift's roster (personnel) and jobs remain visible at all times.
- **Active shift emphasis:** Shift(s) matching the current time automatically expand, switch to their vivid accent color (`S1` sky, `S2` indigo, `S3` amber, `OH` emerald), and show a pulsing **`ACTIVE NOW`** badge. Standby shifts stay muted with a **`STANDBY`** badge.
- **Dynamic layout adapts to active shift count:**
  - `0` active: equal-width columns.
  - `1` active: spotlight layout (active card `flex: 2.25`, standby `flex: 1`).
  - `2` active (overlap): both active cards expand equally (`flex: 1.75`).
  - `3` active (e.g., `S1` + `S2` + `OH` at `14:30`): smart **2-row grid** — top row shows all 3 active cards wide side-by-side, bottom row shows standby shift(s) in a compact horizontal strip.
  - `4` active: balanced 2×2 grid.
- **Large roster & job lists:** Overflowing personnel pills and job cards automatically paginate every 10 seconds with a `1/N` indicator and smooth fade-in transition (no scrollbars).
- **Silent background refresh (no page reload, no flicker):** Uses background `fetch` + SSE triggers and patches only changed DOM sections while preserving current pagination positions. Shows a green/amber status dot and stale banner if disconnected.

### 3. Display Settings (`/settings/`)
Configure in `SystemSetting`:
- `dashboard_refresh_seconds` — polling fallback interval (default `15s`, range `5–300`).
- `display_mode` — `dark` (`holly`) or `light` (`holly-light`).
- `display_access_mode` — `login` (default, requires `dashboard.monitor`) or `public` (read-only).
- `display_token` — optional URL token for `public` mode (`/display/?token=<token>`). Supports rotate & revoke.
- `display_frame_ancestors` — CSP `frame-ancestors` origin allowlist for Zabbix iframe embedding.

---

## Quick Start

### Recommended (Docker)

```bash
cp .env.dev.example .env
make dev          # http://127.0.0.1:8000
make migrate
make seed         # roles, default shifts, and system settings
```

### Windows / Without `make` (Docker directly)

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py migrate
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py seed_roles
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py seed_shifts
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py seed_settings
```

Optional dummy data for development/demo:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py seed_roster_dummy
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec web python manage.py seed_jobs_dummy
```

### Local Fallback (SQLite, dev only)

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

---

## Common Commands

| `make` Command | Docker Equivalent | Purpose |
|---|---|---|
| `make dev` | `docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d` | Start dev stack (hot reload) |
| `make prod` | `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d` | Start production stack |
| `make test` | `... exec -T web pytest` | Run test suite |
| `make check` | `... exec -T web sh -c "ruff check . && python manage.py check && python manage.py makemigrations --check --dry-run && python manage.py check_i18n && pytest"` | Full quality gate |
| `make migrate` | `... exec -T web python manage.py migrate` | Apply migrations |
| `make seed` | `seed_roles`, `seed_shifts`, `seed_settings` | Seed baseline data |
| `make css` | Tailwind standalone CLI build | Rebuild `static/css/app.css` |
| `make backup` | `pg_dump` with rotation | Backup PostgreSQL |
| `make audit` | `pip-audit` | Dependency vulnerability check |

---

## Project Layout

```text
config/       settings (base/dev/prod), ASGI/WSGI, root URLs
apps/         accounts, master, roster, jobs, importer, dashboard, audit, core
templates/    base layout, component partials, and per-app templates
static/       committed CSS, self-hosted fonts, Lucide sprite, DataTables, JS
docker/       Dockerfile (multi-stage dev/prod), nginx config, scheduler cron
locale/       id / en translation catalogs
docs/         BRD and security checklist
tests/        pytest test suite
graphify-out/ code knowledge graph
```

---

## Documentation

- [`docs/BRD.md`](docs/BRD.md) — Business Requirements Document (source of truth for **WHAT**)
- [`PROGRESS.md`](PROGRESS.md) — Current state, completed phases, decisions, and open items (**WHERE**)
- [`AGENTS.md`](AGENTS.md) — Architecture rules, coding conventions, and session workflow (**HOW**)
- `.opencode/skills/` — Domain, Django, UI, testing, Excel, and handoff guides
- `graphify-out/` — Code knowledge graph (`graphify query "<question>"`)
