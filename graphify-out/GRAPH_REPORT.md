# Graph Report - holly_shift  (2026-11-10)

## Corpus Check
- 116 files · ~153,604 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 736 nodes · 1052 edges · 89 communities (70 shown, 19 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 86 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b27893bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- accounts/models.py
- test_settings.py
- user_views.py
- bash
- accounts/forms.py
- test_throttle.py
- test_profile.py
- test_users_ui.py
- test_permissions.py
- test_i18n.py
- test_password.py
- AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)
- User
- test_audit_ui.py
- test_roles_ui.py
- record
- PROGRESS.md — Sumber kebenaran progres proyek
- core/views.py
- test_auth.py
- Permission
- test_accounts.py
- base.py
- audit/views.py
- test_ui_catalog.py
- permission_codes
- test_health.py
- AuditLog
- AccountsConfig
- CoreConfig
- DashboardConfig
- ImporterConfig
- JobsConfig
- MasterConfig
- RosterConfig
- wait_for_db.py
- graphify.js
- accounts/migrations/0001_initial.py
- 0002_role_is_super_admin.py
- audit/migrations/0001_initial.py
- core/migrations/0001_initial.py
- master/migrations/0001_initial.py
- asgi.py
- config/urls.py
- docker/entrypoint.sh
- scheduler/entrypoint.sh
- test_audit.py
- Holly Shift
- Business Requirements Document (BRD)
- UserPasswordResetView
- audit_csv_response
- Role
- Django conventions
- UI design system - "Futuristic Clean"
- Excel import/export
- Shift domain rules (summary of BRD section 8; BRD wins on conflict)
- Security Checklist — Phase 1
- Session handoff
- Testing standards
- PermissionRequiredMixin
- audit/services.py

## God Nodes (most connected - your core abstractions)
1. `User` - 41 edges
2. `Role` - 34 edges
3. `Permission` - 28 edges
4. `Business Requirements Document (BRD)` - 26 edges
5. `record()` - 24 edges
6. `bash` - 24 edges
7. `PermissionRequiredMixin` - 22 edges
8. `AuditLog` - 22 edges
9. `SystemSetting` - 19 edges
10. `AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)` - 18 edges

## Surprising Connections (you probably didn't know these)
- `test_photo_limit_uses_setting()` --calls--> `ProfileForm`  [EXTRACTED]
  tests/test_settings.py → apps/accounts/forms.py
- `ProtectedView` --uses--> `Permission`  [INFERRED]
  tests/test_permissions.py → apps/accounts/models.py
- `ProtectedView` --uses--> `Role`  [INFERRED]
  tests/test_permissions.py → apps/accounts/models.py
- `ProtectedView` --uses--> `User`  [INFERRED]
  tests/test_permissions.py → apps/accounts/models.py
- `ProtectedView` --uses--> `PermissionRequiredMixin`  [INFERRED]
  tests/test_permissions.py → apps/accounts/permissions.py

## Import Cycles
- None detected.

## Communities (89 total, 19 thin omitted)

### Community 0 - "accounts/models.py"
Cohesion: 0.15
Nodes (9): register, UserAdmin, Initial permission catalog and built-in role seeds (BRD section 6)., Command, atomic, BaseCommand, Seed the permission catalog and built-in roles. Idempotent., Accounts models: custom user, role and permission (FR-AUTH, FR-RBAC). (+1 more)

### Community 1 - "test_settings.py"
Cohesion: 0.06
Nodes (32): Meta, System settings form for Super Admins (FR-SET-01, FR-SET-03)., SystemSettingForm, Command, BaseCommand, Seed the singleton system settings row. Idempotent., DisplayMode, Meta (+24 more)

### Community 2 - "user_views.py"
Cohesion: 0.18
Nodes (11): Create/edit a user account; one role per user (FR-AUTH-08)., ResetPasswordForm, UserCreateForm, UserForm, CreateView, ListView, UpdateView, User management UI for administrators (P1-T10, P1-T11). (+3 more)

### Community 3 - "bash"
Cohesion: 0.07
Nodes (29): autoupdate, docker compose*, docker system prune*, docker volume rm*, git add*, git checkout -b*, git clean*, git commit* (+21 more)

### Community 4 - "accounts/forms.py"
Cohesion: 0.08
Nodes (31): EmailOrUsernameAuthenticationForm, ProfileForm, Authentication, profile and management forms., Let a user edit their photo, language and theme (FR-AUTH-07)., LoginView, LogoutView, PasswordChangeView, ProfileView (+23 more)

### Community 5 - "test_throttle.py"
Cohesion: 0.15
Nodes (21): EmailOrUsernameBackend, Authentication backend allowing login with either username or email., Authenticate against the username first, then the (unique) email., is_locked(), _key(), Login throttling: temporary lockout after repeated failures (FR-AUTH-06)., Return True when the identifier/IP pair exceeded the failure limit., Record a failed attempt and return the running count for this window. (+13 more)

### Community 6 - "test_profile.py"
Cohesion: 0.08
Nodes (18): ForcePasswordChangeMiddleware, Account middleware: forced password change and per-user language., Activate the signed-in user's saved language (P1-T05)., UserLanguageMiddleware, IdleTimeoutMiddleware, Core middleware: enforce the configured idle timeout (FR-SET-03)., get_settings(), Return the singleton settings row (created with defaults if needed). (+10 more)

### Community 7 - "test_users_ui.py"
Cohesion: 0.15
Nodes (13): manager(), django_db, fixture, Tests for the user management UI and Super Admin floor (P1-T10, P1-T11)., roles(), test_create_user_rejects_weak_password(), test_create_user_sets_temporary_password(), test_last_super_admin_cannot_be_deactivated() (+5 more)

### Community 8 - "test_permissions.py"
Cohesion: 0.18
Nodes (16): permission_required(), Function-view decorator requiring every given permission code., ProtectedView, django_db, fixture, View, Tests for permission catalog, seeding and server-side enforcement (P1-T07,…, test_decorator_allows_user_with_permission() (+8 more)

### Community 9 - "test_i18n.py"
Cohesion: 0.18
Nodes (14): Command, diff_msgids(), parse_msgids(), BaseCommand, Verify that locale/id and locale/en .po files expose the same msgids., Return every msgid (including plurals) from a .po file body., Return (only_in_id, only_in_en)., _unquote() (+6 more)

### Community 10 - "test_password.py"
Cohesion: 0.15
Nodes (8): Validate and set a temporary password, forcing a change on next login. Used by…, set_temporary_password(), parametrize, fixture, Tests for password policy, forced change and admin reset (P1-T03)., test_set_temporary_password_hashes_and_flags(), test_set_temporary_password_rejects_weak(), user()

### Community 11 - "AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)"
Cohesion: 0.11
Nodes (18): 0. Project in one paragraph, 10. Vibe-coding best practices, 11. UI/UX (summary; details in `ui-design-system` skill), 12. Data & domain invariants (summary; details in `shift-domain-rules` skill), 13. Definition of Done, 14. Git conventions, 15. When blocked or unsure, 1. SESSION START (mandatory, in this order) (+10 more)

### Community 12 - "User"
Cohesion: 0.14
Nodes (13): AbstractUser, Return True when the user's role grants the given permission code., Application user. Login accepts username or email., Theme, User, create_user(), ensure_super_admin_floor(), _is_active_super_admin() (+5 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (13): make_log(), django_db, fixture, Tests for the Activity Log viewer and export (P1-T13)., test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action() (+5 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (6): admin_client(), django_db, fixture, Tests for the role management UI (P1-T09)., seeded(), test_role_list_requires_login()

### Community 15 - "record"
Cohesion: 0.20
Nodes (11): Any, AuditConfig, AppConfig, atomic, Write one immutable audit entry (FR-AUD-01)., record(), log_login(), log_login_failed() (+3 more)

### Community 16 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.13
Nodes (14): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027) (+6 more)

### Community 17 - "core/views.py"
Cohesion: 0.19
Nodes (10): health(), home(), HttpRequest, HttpResponse, Health, landing, and development-only design catalog endpoints., Landing page after sign-in; modules arrive in later phases., Render the component catalog. Available only while DEBUG is on., Lightweight liveness probe used by Docker and monitoring. (+2 more)

### Community 18 - "test_auth.py"
Cohesion: 0.15
Nodes (5): django_db, fixture, Tests for authentication: email/username login, logout, idle timeout (P1-T02)., test_login_page_renders(), user()

### Community 19 - "Permission"
Cohesion: 0.14
Nodes (17): Meta, Role name, description and permission assignment (FR-RBAC-02)., RoleForm, Meta, Permission, A capability referenced by codename in the server-side checks., permission_groups(), CreateView (+9 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (8): django_db, Tests for the custom user, role and permission models (P1-T01, P1-T07)., test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 21 - "base.py"
Cohesion: 0.32
Nodes (5): env_bool(), env_list(), Base settings shared by every environment., Development settings: hot reload, verbose errors., Production settings: secure defaults, HTTPS behind the internal reverse proxy.

### Community 22 - "audit/views.py"
Cohesion: 0.16
Nodes (9): AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date(), ListView, View, Activity Log viewer: filters, pagination and CSV export (FR-AUD-03)., Apply the viewer filters; dates are interpreted in Asia/Jakarta (BR-16). (+1 more)

### Community 23 - "test_ui_catalog.py"
Cohesion: 0.47
Nodes (5): django_db, Design system catalog is reachable only while DEBUG is on (P0-T09)., test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 24 - "permission_codes"
Cohesion: 0.40
Nodes (4): permission_codes(), HttpRequest, Template helpers shared by every page., Expose the signed-in user's permission codes and debug flag to templates.

### Community 25 - "test_health.py"
Cohesion: 0.50
Nodes (4): django_db, Health endpoint smoke test (FR-OPS-03)., test_health_returns_ok(), test_home_returns_ok()

### Community 26 - "AuditLog"
Cohesion: 0.15
Nodes (8): AuditLogAdmin, register, Action, AuditLog, Meta, Immutable audit trail (FR-AUD-01, FR-AUD-02)., Timestamp in Asia/Jakarta for display (BR-16)., System settings service: read singleton and audit updates (FR-SET).

### Community 72 - "test_audit.py"
Cohesion: 0.22
Nodes (6): django_db, fixture, Tests for audit recording and auth integration (P1-T12)., test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 73 - "Holly Shift"
Cohesion: 0.25
Nodes (7): Commands, Documentation, Holly Shift, Layout, Quick start, Stack, Status

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 76 - "audit_csv_response"
Cohesion: 0.40
Nodes (5): audit_csv_response(), HttpResponse, CSV export helpers with formula-injection protection (FR-AUD-03)., Neutralise spreadsheet formula injection in exported text., safe_cell()

### Community 77 - "Role"
Cohesion: 0.22
Nodes (14): A named bundle of permissions. One user has exactly one role., Role, create_role(), delete_role(), atomic, Account services: password lifecycle and role management., Admin reset: set a temporary password and force a change (FR-AUTH-05)., Create a custom role and audit it (FR-RBAC-01, FR-RBAC-06). (+6 more)

### Community 78 - "Django conventions"
Cohesion: 0.14
Nodes (13): Audit, Django conventions, Forms & validation, i18n, Layering, Management commands, Migrations, Models (+5 more)

### Community 79 - "UI design system - "Futuristic Clean""
Cohesion: 0.15
Nodes (12): Accessibility, Components (build once, reuse), Done check for any screen, Layout, Principles, Room display (1920x1080), States, Status colors (consistent everywhere) (+4 more)

### Community 80 - "Excel import/export"
Cohesion: 0.17
Nodes (11): Error report, Excel import/export, Export safety, History & audit, Job import, Performance, Principles, Roster import (+3 more)

### Community 81 - "Shift domain rules (summary of BRD section 8; BRD wins on conflict)"
Cohesion: 0.20
Nodes (9): Carry-over (scheduler, idempotent), Conflicts, Display privacy, Job status machine, Numbers, Operational day, Roster, Shift domain rules (summary of BRD section 8; BRD wins on conflict) (+1 more)

### Community 82 - "Security Checklist — Phase 1"
Cohesion: 0.25
Nodes (7): Audit & data protection, Authentication & sessions, Authorization, CSRF & input handling, Dependencies, Security Checklist — Phase 1, Transport & deployment (pending tooling)

### Community 83 - "Session handoff"
Cohesion: 0.25
Nodes (7): CURRENT STATE must always answer, During, End, Never, Session handoff, Start, Why

### Community 84 - "Testing standards"
Cohesion: 0.25
Nodes (7): Coverage targets, Definition of Done (tests part), Integration tests (few, valuable), Mandatory coverage areas, Rules, Testing standards, Tools

### Community 85 - "PermissionRequiredMixin"
Cohesion: 0.38
Nodes (4): PermissionRequiredMixin, Server-side permission enforcement (FR-RBAC, never role-name checks)., Class-based view mixin requiring every code in ``permission_required``., _required_codes()

### Community 86 - "audit/services.py"
Cohesion: 0.50
Nodes (3): client_ip(), Audit recording service. Every state change goes through here (skill: audit)., Resolve the caller IP, honouring the reverse proxy header.

## Knowledge Gaps
- **178 isolated node(s):** `Migration`, `Migration`, `Theme`, `Migration`, `Action` (+173 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `accounts/models.py`, `test_settings.py`, `user_views.py`, `accounts/forms.py`, `test_throttle.py`, `test_profile.py`, `test_users_ui.py`, `test_audit.py`, `test_permissions.py`, `test_password.py`, `UserPasswordResetView`, `Role`, `test_audit_ui.py`, `test_roles_ui.py`, `test_auth.py`, `Permission`, `test_accounts.py`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `AuditLog` connect `AuditLog` to `test_settings.py`, `accounts/forms.py`, `test_profile.py`, `test_users_ui.py`, `test_audit.py`, `Role`, `test_audit_ui.py`, `record`, `test_roles_ui.py`, `audit/views.py`, `audit/services.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `Role` connect `Role` to `accounts/models.py`, `test_settings.py`, `user_views.py`, `accounts/forms.py`, `test_users_ui.py`, `test_permissions.py`, `test_audit_ui.py`, `test_roles_ui.py`, `Permission`, `test_accounts.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Role` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Role` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Permission` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Permission` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Migration`, `Migration`, `Theme` to the rest of the system?**
  _178 weakly-connected nodes found - possible documentation gaps or missing edges._