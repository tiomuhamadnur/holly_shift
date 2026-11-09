# Graph Report - .  (2026-11-10)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 572 nodes · 901 edges · 72 communities (53 shown, 19 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 86 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ab2c78cd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44

## God Nodes (most connected - your core abstractions)
1. `User` - 41 edges
2. `Role` - 34 edges
3. `Permission` - 28 edges
4. `record()` - 24 edges
5. `bash` - 24 edges
6. `PermissionRequiredMixin` - 22 edges
7. `AuditLog` - 22 edges
8. `SystemSetting` - 19 edges
9. `ProfileForm` - 15 edges
10. `UserForm` - 12 edges

## Surprising Connections (you probably didn't know these)
- `test_photo_limit_uses_setting()` --calls--> `ProfileForm`  [EXTRACTED]
  tests/test_settings.py → apps/accounts/forms.py
- `ProtectedView` --uses--> `User`  [INFERRED]
  tests/test_permissions.py → apps/accounts/models.py
- `test_profile_form_rejects_oversize_file()` --calls--> `ProfileForm`  [EXTRACTED]
  tests/test_profile.py → apps/accounts/forms.py
- `test_user_language_middleware_activates_saved_language()` --calls--> `UserLanguageMiddleware`  [EXTRACTED]
  tests/test_profile.py → apps/accounts/middleware.py
- `ProtectedView` --uses--> `Permission`  [INFERRED]
  tests/test_permissions.py → apps/accounts/models.py

## Import Cycles
- None detected.

## Communities (72 total, 19 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.07
Nodes (43): register, UserAdmin, Initial permission catalog and built-in role seeds (BRD section 6)., Meta, Role name, description and permission assignment (FR-RBAC-02)., RoleForm, Command, atomic (+35 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (37): Meta, System settings form for Super Admins (FR-SET-01, FR-SET-03)., SystemSettingForm, Command, BaseCommand, Seed the singleton system settings row. Idempotent., IdleTimeoutMiddleware, Core middleware: enforce the configured idle timeout (FR-SET-03). (+29 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (28): AbstractUser, Create/edit a user account; one role per user (FR-AUTH-08)., ResetPasswordForm, UserCreateForm, UserForm, Return True when the user's role grants the given permission code., Application user. Login accepts username or email., Theme (+20 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (29): autoupdate, docker compose*, docker system prune*, docker volume rm*, git add*, git checkout -b*, git clean*, git commit* (+21 more)

### Community 4 - "Community 4"
Cohesion: 0.10
Nodes (18): EmailOrUsernameAuthenticationForm, ProfileForm, Authentication, profile and management forms., Let a user edit their photo, language and theme (FR-AUTH-07)., LoginView, LogoutView, PasswordChangeView, ProfileView (+10 more)

### Community 5 - "Community 5"
Cohesion: 0.15
Nodes (21): EmailOrUsernameBackend, Authentication backend allowing login with either username or email., Authenticate against the username first, then the (unique) email., is_locked(), _key(), Login throttling: temporary lockout after repeated failures (FR-AUTH-06)., Return True when the identifier/IP pair exceeded the failure limit., Record a failed attempt and return the running count for this window. (+13 more)

### Community 6 - "Community 6"
Cohesion: 0.11
Nodes (14): ForcePasswordChangeMiddleware, Account middleware: forced password change and per-user language., Activate the signed-in user's saved language (P1-T05)., UserLanguageMiddleware, media_root(), django_db, fixture, Tests for the profile screen and per-user language (P1-T05). (+6 more)

### Community 7 - "Community 7"
Cohesion: 0.15
Nodes (13): manager(), django_db, fixture, Tests for the user management UI and Super Admin floor (P1-T10, P1-T11)., roles(), test_create_user_rejects_weak_password(), test_create_user_sets_temporary_password(), test_last_super_admin_cannot_be_deactivated() (+5 more)

### Community 8 - "Community 8"
Cohesion: 0.18
Nodes (15): permission_required(), Server-side permission enforcement (FR-RBAC, never role-name checks)., Function-view decorator requiring every given permission code., django_db, fixture, Tests for permission catalog, seeding and server-side enforcement (P1-T07,…, test_decorator_allows_user_with_permission(), test_decorator_denies_without_permission() (+7 more)

### Community 9 - "Community 9"
Cohesion: 0.18
Nodes (14): Command, diff_msgids(), parse_msgids(), BaseCommand, Verify that locale/id and locale/en .po files expose the same msgids., Return every msgid (including plurals) from a .po file body., Return (only_in_id, only_in_en)., _unquote() (+6 more)

### Community 10 - "Community 10"
Cohesion: 0.15
Nodes (8): Validate and set a temporary password, forcing a change on next login. Used by…, set_temporary_password(), parametrize, fixture, Tests for password policy, forced change and admin reset (P1-T03)., test_set_temporary_password_hashes_and_flags(), test_set_temporary_password_rejects_weak(), user()

### Community 11 - "Community 11"
Cohesion: 0.16
Nodes (9): AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date(), ListView, View, Activity Log viewer: filters, pagination and CSV export (FR-AUD-03)., Apply the viewer filters; dates are interpreted in Asia/Jakarta (BR-16). (+1 more)

### Community 12 - "Community 12"
Cohesion: 0.23
Nodes (13): compress_image(), _encode(), _flatten_to_rgb(), Image compression helper (P1-T06). Used for profile photos and (later) job…, Resize and re-encode an image to a compact JPEG. Raises ``ValidationError``…, ContentFile, Image, image_bytes() (+5 more)

### Community 13 - "Community 13"
Cohesion: 0.20
Nodes (13): make_log(), django_db, fixture, Tests for the Activity Log viewer and export (P1-T13)., test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action() (+5 more)

### Community 14 - "Community 14"
Cohesion: 0.14
Nodes (6): admin_client(), django_db, fixture, Tests for the role management UI (P1-T09)., seeded(), test_role_list_requires_login()

### Community 15 - "Community 15"
Cohesion: 0.22
Nodes (12): Any, client_ip(), atomic, Audit recording service. Every state change goes through here (skill: audit)., Resolve the caller IP, honouring the reverse proxy header., Write one immutable audit entry (FR-AUD-01)., record(), log_login() (+4 more)

### Community 16 - "Community 16"
Cohesion: 0.16
Nodes (7): AuditLogAdmin, register, Action, AuditLog, Meta, Immutable audit trail (FR-AUD-01, FR-AUD-02)., Timestamp in Asia/Jakarta for display (BR-16).

### Community 17 - "Community 17"
Cohesion: 0.19
Nodes (10): health(), home(), HttpRequest, HttpResponse, Health, landing, and development-only design catalog endpoints., Landing page after sign-in; modules arrive in later phases., Render the component catalog. Available only while DEBUG is on., Lightweight liveness probe used by Docker and monitoring. (+2 more)

### Community 18 - "Community 18"
Cohesion: 0.15
Nodes (5): django_db, fixture, Tests for authentication: email/username login, logout, idle timeout (P1-T02)., test_login_page_renders(), user()

### Community 19 - "Community 19"
Cohesion: 0.22
Nodes (6): django_db, fixture, Tests for audit recording and auth integration (P1-T12)., test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 20 - "Community 20"
Cohesion: 0.39
Nodes (8): django_db, Tests for the custom user, role and permission models (P1-T01, P1-T07)., test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 21 - "Community 21"
Cohesion: 0.32
Nodes (5): env_bool(), env_list(), Base settings shared by every environment., Development settings: hot reload, verbose errors., Production settings: secure defaults, HTTPS behind the internal reverse proxy.

### Community 22 - "Community 22"
Cohesion: 0.40
Nodes (5): audit_csv_response(), HttpResponse, CSV export helpers with formula-injection protection (FR-AUD-03)., Neutralise spreadsheet formula injection in exported text., safe_cell()

### Community 23 - "Community 23"
Cohesion: 0.47
Nodes (5): django_db, Design system catalog is reachable only while DEBUG is on (P0-T09)., test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 24 - "Community 24"
Cohesion: 0.40
Nodes (4): permission_codes(), HttpRequest, Template helpers shared by every page., Expose the signed-in user's permission codes and debug flag to templates.

### Community 25 - "Community 25"
Cohesion: 0.50
Nodes (4): django_db, Health endpoint smoke test (FR-OPS-03)., test_health_returns_ok(), test_home_returns_ok()

## Knowledge Gaps
- **43 isolated node(s):** `Migration`, `Migration`, `Theme`, `Migration`, `Action` (+38 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `Community 2` to `Community 0`, `Community 1`, `Community 4`, `Community 5`, `Community 6`, `Community 7`, `Community 8`, `Community 10`, `Community 13`, `Community 14`, `Community 18`, `Community 19`, `Community 20`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Why does `AuditLog` connect `Community 16` to `Community 0`, `Community 1`, `Community 4`, `Community 6`, `Community 7`, `Community 11`, `Community 13`, `Community 14`, `Community 15`, `Community 19`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Why does `Role` connect `Community 0` to `Community 1`, `Community 2`, `Community 4`, `Community 7`, `Community 8`, `Community 13`, `Community 14`, `Community 20`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Role` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Role` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `Permission` (e.g. with `UserAdmin` and `EmailOrUsernameAuthenticationForm`) actually correct?**
  _`Permission` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Migration`, `Migration`, `Theme` to the rest of the system?**
  _43 weakly-connected nodes found - possible documentation gaps or missing edges._