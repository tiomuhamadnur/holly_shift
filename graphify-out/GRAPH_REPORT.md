# Graph Report - holly_shift  (2026-11-10)

## Corpus Check
- 116 files · ~153,411 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 614 nodes · 940 edges · 78 communities (58 shown, 20 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 86 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a652253f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Role
- test_settings.py
- accounts/forms.py
- bash
- accounts/views.py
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
- PermissionRequiredMixin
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
- Personnel
- UserPasswordResetView
- audit_csv_response
- AuditConfig

## God Nodes (most connected - your core abstractions)
1. `User` - 41 edges
2. `Role` - 34 edges
3. `Permission` - 28 edges
4. `record()` - 24 edges
5. `bash` - 24 edges
6. `PermissionRequiredMixin` - 22 edges
7. `AuditLog` - 22 edges
8. `SystemSetting` - 19 edges
9. `AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)` - 18 edges
10. `ProfileForm` - 15 edges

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

## Communities (78 total, 20 thin omitted)

### Community 0 - "Role"
Cohesion: 0.14
Nodes (14): register, UserAdmin, Initial permission catalog and built-in role seeds (BRD section 6)., Command, atomic, BaseCommand, Seed the permission catalog and built-in roles. Idempotent., Meta (+6 more)

### Community 1 - "test_settings.py"
Cohesion: 0.06
Nodes (37): Meta, System settings form for Super Admins (FR-SET-01, FR-SET-03)., SystemSettingForm, Command, BaseCommand, Seed the singleton system settings row. Idempotent., IdleTimeoutMiddleware, Core middleware: enforce the configured idle timeout (FR-SET-03). (+29 more)

### Community 2 - "accounts/forms.py"
Cohesion: 0.15
Nodes (12): Authentication, profile and management forms., Create/edit a user account; one role per user (FR-AUTH-08)., ResetPasswordForm, UserCreateForm, UserForm, CreateView, ListView, UpdateView (+4 more)

### Community 3 - "bash"
Cohesion: 0.07
Nodes (29): autoupdate, docker compose*, docker system prune*, docker volume rm*, git add*, git checkout -b*, git clean*, git commit* (+21 more)

### Community 4 - "accounts/views.py"
Cohesion: 0.10
Nodes (25): EmailOrUsernameAuthenticationForm, ProfileForm, Let a user edit their photo, language and theme (FR-AUTH-07)., LoginView, LogoutView, PasswordChangeView, ProfileView, UpdateView (+17 more)

### Community 5 - "test_throttle.py"
Cohesion: 0.15
Nodes (21): EmailOrUsernameBackend, Authentication backend allowing login with either username or email., Authenticate against the username first, then the (unique) email., is_locked(), _key(), Login throttling: temporary lockout after repeated failures (FR-AUTH-06)., Return True when the identifier/IP pair exceeded the failure limit., Record a failed attempt and return the running count for this window. (+13 more)

### Community 6 - "test_profile.py"
Cohesion: 0.11
Nodes (14): ForcePasswordChangeMiddleware, Account middleware: forced password change and per-user language., Activate the signed-in user's saved language (P1-T05)., UserLanguageMiddleware, media_root(), django_db, fixture, Tests for the profile screen and per-user language (P1-T05). (+6 more)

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
Cohesion: 0.11
Nodes (25): AbstractUser, Return True when the user's role grants the given permission code., Application user. Login accepts username or email., Theme, User, create_role(), create_user(), delete_role() (+17 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (13): make_log(), django_db, fixture, Tests for the Activity Log viewer and export (P1-T13)., test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action() (+5 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (6): admin_client(), django_db, fixture, Tests for the role management UI (P1-T09)., seeded(), test_role_list_requires_login()

### Community 15 - "record"
Cohesion: 0.22
Nodes (12): Any, client_ip(), atomic, Audit recording service. Every state change goes through here (skill: audit)., Resolve the caller IP, honouring the reverse proxy header., Write one immutable audit entry (FR-AUD-01)., record(), log_login() (+4 more)

### Community 16 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.13
Nodes (14): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027) (+6 more)

### Community 17 - "core/views.py"
Cohesion: 0.19
Nodes (10): health(), home(), HttpRequest, HttpResponse, Health, landing, and development-only design catalog endpoints., Landing page after sign-in; modules arrive in later phases., Render the component catalog. Available only while DEBUG is on., Lightweight liveness probe used by Docker and monitoring. (+2 more)

### Community 18 - "test_auth.py"
Cohesion: 0.15
Nodes (5): django_db, fixture, Tests for authentication: email/username login, logout, idle timeout (P1-T02)., test_login_page_renders(), user()

### Community 19 - "PermissionRequiredMixin"
Cohesion: 0.13
Nodes (18): Meta, Role name, description and permission assignment (FR-RBAC-02)., RoleForm, PermissionRequiredMixin, Server-side permission enforcement (FR-RBAC, never role-name checks)., Class-based view mixin requiring every code in ``permission_required``., _required_codes(), permission_groups() (+10 more)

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
Cohesion: 0.16
Nodes (7): AuditLogAdmin, register, Action, AuditLog, Meta, Immutable audit trail (FR-AUD-01, FR-AUD-02)., Timestamp in Asia/Jakarta for display (BR-16).

### Community 72 - "test_audit.py"
Cohesion: 0.22
Nodes (6): django_db, fixture, Tests for audit recording and auth integration (P1-T12)., test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 73 - "Holly Shift"
Cohesion: 0.25
Nodes (7): Commands, Documentation, Holly Shift, Layout, Quick start, Stack, Status

### Community 74 - "Personnel"
Cohesion: 0.29
Nodes (5): Meta, Personnel, Master data models. Personnel is introduced early because User links to it., A staff member (organic or outsourced/TAD). Full CRUD arrives in P2., Type

### Community 76 - "audit_csv_response"
Cohesion: 0.40
Nodes (5): audit_csv_response(), HttpResponse, CSV export helpers with formula-injection protection (FR-AUD-03)., Neutralise spreadsheet formula injection in exported text., safe_cell()

## Knowledge Gaps
- **79 isolated node(s):** `CURRENT STATE (tulis ulang setiap sesi)`, `Timeline baseline (PO boleh mengubah kapan saja → catat di Timeline Change Log)`, `Phase 0 — Fondasi & Tooling (9–22 Nov 2026)`, `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)`, `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` (+74 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `Role`, `test_settings.py`, `accounts/forms.py`, `accounts/views.py`, `test_throttle.py`, `test_profile.py`, `test_users_ui.py`, `test_audit.py`, `test_permissions.py`, `test_password.py`, `UserPasswordResetView`, `test_audit_ui.py`, `test_roles_ui.py`, `test_auth.py`, `test_accounts.py`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
- **Why does `AuditLog` connect `AuditLog` to `test_settings.py`, `accounts/views.py`, `test_profile.py`, `test_users_ui.py`, `test_audit.py`, `User`, `test_audit_ui.py`, `test_roles_ui.py`, `record`, `audit/views.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Why does `Role` connect `Role` to `test_settings.py`, `accounts/forms.py`, `accounts/views.py`, `test_users_ui.py`, `test_permissions.py`, `User`, `test_audit_ui.py`, `test_roles_ui.py`, `PermissionRequiredMixin`, `test_accounts.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Role` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Role` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Permission` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Permission` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `CURRENT STATE (tulis ulang setiap sesi)`, `Timeline baseline (PO boleh mengubah kapan saja → catat di Timeline Change Log)`, `Phase 0 — Fondasi & Tooling (9–22 Nov 2026)` to the rest of the system?**
  _79 weakly-connected nodes found - possible documentation gaps or missing edges._