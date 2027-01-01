# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 197 files · ~207,699 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 25 file(s) not represented in the graph (top: (none) 8, .css 6, .woff2 6)

## Summary
- 1892 nodes · 4287 edges · 155 communities (86 shown, 69 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 243 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d40e2fa9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- django_db
- SystemSetting
- user_views.py
- opencode.json
- test_master_shifts.py
- test_throttle.py
- test_profile.py
- test_users_ui.py
- test_permissions.py
- test_i18n.py
- test_password.py
- AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)
- import_master_workbook
- test_audit_ui.py
- test_roles_ui.py
- master/services.py
- PermissionRequiredMixin
- master/forms.py
- test_auth.py
- reports.py
- test_accounts.py
- base.py
- test_master_tool.py
- permission_codes
- test_health.py
- jobs/services.py
- AccountsConfig
- CoreConfig
- DashboardConfig
- ImporterConfig
- JobsConfig
- MasterConfig
- RosterConfig
- JobTool
- accounts/migrations/0001_initial.py
- 0002_role_is_super_admin.py
- audit/migrations/0001_initial.py
- core/migrations/0001_initial.py
- master/migrations/0001_initial.py
- audit/views.py
- docker/entrypoint.sh
- scheduler/entrypoint.sh
- dashboard/views.py
- importer/views.py
- test_roster.py
- test_roster_excel.py
- environment
- accounts/forms.py
- accounts/models.py
- Business Requirements Document (BRD)
- .opencode/opencode.json
- compress_image
- test_master_personnel.py
- Django conventions
- UI design system - "Futuristic Clean"
- Excel import/export
- Shift domain rules (summary of BRD section 8; BRD wins on conflict)
- Security Checklist — Phase 1
- Session handoff
- Testing standards
- jobs/views.py
- AuditLog
- 0002_shift.py
- test_master_material.py
- test_importer_framework.py
- create_functional_location
- exporters.py
- master/views.py
- User
- master/models.py
- test_dashboard.py
- django_db
- JobTemplateFormMixin
- ImportBatch
- JobTemplate
- test_home_overview.py
- Any
- PROGRESS.md — Sumber kebenaran progres proyek
- test_jobs.py
- importer/services.py
- master_importers.py
- Personnel
- jobs/carry_over.py
- settings_views.py
- dashboard_stream
- record
- fixture
- RosterEntry
- environment
- scheduler
- Personnel
- services
- environment
- UpdateView
- master/models.py
- healthcheck
- operational_date
- roster/views.py
- nginx
- volumes
- test_dashboard_display.py
- dashboard/services.py
- create_tool
- build
- web
- ui.js
- test_audit.py
- set_material_active
- datatables.js

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 80 edges
2. `record()` - 65 edges
3. `User` - 60 edges
4. `SystemSetting` - 50 edges
5. `Job` - 49 edges
6. `Shift` - 46 edges
7. `Personnel` - 44 edges
8. `Role` - 43 edges
9. `ImportErrorItem` - 39 edges
10. `RosterEntry` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `5. DO` --references--> `SystemSetting`  [INFERRED]
  AGENTS.md → apps/core/models.py
- `7. Architecture rules` --references--> `SystemSetting`  [INFERRED]
  AGENTS.md → apps/core/models.py
- `Settings` --references--> `SystemSetting`  [INFERRED]
  .opencode/skills/django-conventions/SKILL.md → apps/core/models.py
- `Models` --references--> `Attachment`  [INFERRED]
  .opencode/skills/django-conventions/SKILL.md → apps/jobs/models.py

## Import Cycles
- None detected.

## Communities (155 total, 69 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.11
Nodes (22): Migration, Migration, Migration, Migration, Migration, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code() (+14 more)

### Community 1 - "SystemSetting"
Cohesion: 0.09
Nodes (16): Command, SystemSetting, DisplayAccessMode, DisplayMode, Meta, RetentionAction, Theme, Commands (+8 more)

### Community 2 - "user_views.py"
Cohesion: 0.15
Nodes (8): ResetPasswordForm, UserCreateForm, UserForm, Meta, UserCreateView, UserListView, UserPasswordResetView, UserUpdateView

### Community 3 - "opencode.json"
Cohesion: 0.40
Nodes (4): autoupdate, permissions, $schema, share

### Community 4 - "test_master_shifts.py"
Cohesion: 0.24
Nodes (13): make_role(), make_shift(), manager(), test_list_denies_without_permission(), test_list_requires_login(), test_list_shows_shifts(), test_search_matches_code(), test_seed_creates_three_shifts() (+5 more)

### Community 5 - "test_throttle.py"
Cohesion: 0.15
Nodes (12): EmailOrUsernameBackend, is_locked(), _key(), register_failure(), reset_failures(), clear_cache(), test_five_failures_lock_the_identifier(), test_lockout_is_per_ip() (+4 more)

### Community 6 - "test_profile.py"
Cohesion: 0.06
Nodes (19): ProfileForm, Meta, ForcePasswordChangeMiddleware, UserLanguageMiddleware, IdleTimeoutMiddleware, get_settings(), media_root(), test_profile_form_rejects_oversize_file() (+11 more)

### Community 7 - "test_users_ui.py"
Cohesion: 0.15
Nodes (10): manager(), roles(), test_create_user_rejects_weak_password(), test_create_user_sets_temporary_password(), test_last_super_admin_cannot_be_deactivated(), test_last_super_admin_cannot_change_role(), test_super_admin_can_be_deactivated_when_another_remains(), test_update_user_changes_role_and_status() (+2 more)

### Community 8 - "test_permissions.py"
Cohesion: 0.16
Nodes (11): permission_required(), ProtectedView, test_decorator_allows_user_with_permission(), test_decorator_denies_without_permission(), test_decorator_redirects_anonymous(), test_mixin_allows_user_with_permission(), test_mixin_denies_without_permission(), test_mixin_redirects_anonymous() (+3 more)

### Community 9 - "test_i18n.py"
Cohesion: 0.18
Nodes (8): Command, diff_msgids(), parse_msgids(), _unquote(), test_check_i18n_detects_drift(), test_check_i18n_passes_for_project_locales(), test_diff_msgids_reports_both_directions(), test_parse_msgids_handles_multiline_and_plural()

### Community 10 - "test_password.py"
Cohesion: 0.16
Nodes (4): set_temporary_password(), test_set_temporary_password_hashes_and_flags(), test_set_temporary_password_rejects_weak(), user()

### Community 11 - "AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)"
Cohesion: 0.11
Nodes (18): 0. Project in one paragraph, 10. Vibe-coding best practices, 11. UI/UX (summary; details in `ui-design-system` skill), 12. Data & domain invariants (summary; details in `shift-domain-rules` skill), 13. Definition of Done, 14. Git conventions, 15. When blocked or unsure, 1. SESSION START (mandatory, in this order) (+10 more)

### Community 12 - "import_master_workbook"
Cohesion: 0.21
Nodes (13): export_master_workbook(), import_master_workbook(), _make_role(), _make_workbook(), test_export_all_remaining_master_keys(), test_export_master_sanitizes_formula_injection(), test_import_equipment_material_tool_and_template_three_sheets(), test_import_floc_hierarchy_and_cycle_rejection() (+5 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (10): make_log(), test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action(), test_filter_by_username(), test_filter_dates_use_jakarta_time(), test_pagination_splits_entries() (+2 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (3): admin_client(), seeded(), test_role_list_requires_login()

### Community 15 - "master/services.py"
Cohesion: 0.18
Nodes (8): create_equipment(), create_material(), _equipment_snapshot(), _material_snapshot(), _shift_snapshot(), update_equipment(), update_material(), update_shift()

### Community 16 - "PermissionRequiredMixin"
Cohesion: 0.10
Nodes (11): RoleForm, Meta, PermissionRequiredMixin, _required_codes(), permission_groups(), RoleCreateView, RoleDeleteView, RoleFormContextMixin (+3 more)

### Community 17 - "master/forms.py"
Cohesion: 0.08
Nodes (23): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+15 more)

### Community 19 - "reports.py"
Cohesion: 0.24
Nodes (9): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), _sample_errors(), test_build_error_report_csv_sanitizes_formula_injection(), test_build_error_report_xlsx_sanitizes_formula_injection() (+1 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.13
Nodes (18): make_role(), manager(), viewer(), make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission() (+10 more)

### Community 26 - "jobs/services.py"
Cohesion: 0.09
Nodes (17): publish_dashboard_event(), JobStatusEvent, Meta, JobTool, Meta, _actor_or_none(), add_job_tool(), compute_readiness_percent() (+9 more)

### Community 35 - "JobTool"
Cohesion: 0.11
Nodes (9): JobAssignee, Meta, JobCarryOver, Meta, JobMaterial, Meta, JobHandoverNoteView, JobMaterialToggleView (+1 more)

### Community 42 - "audit/views.py"
Cohesion: 0.12
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 53 - "dashboard/views.py"
Cohesion: 0.13
Nodes (12): _apply_frame_ancestors(), dashboard_partial(), dashboard_summary_api(), _display_access_check(), _display_context(), _has_monitor_permission(), _parse_date(), public_summary_api() (+4 more)

### Community 55 - "importer/views.py"
Cohesion: 0.08
Nodes (10): test_audit_datatables_uses_existing_filters(), test_datatable_assets_are_self_hosted(), test_job_search_datatables_returns_filtered_rows(), test_master_datatables_requires_permission(), test_master_datatables_returns_paginated_json_rows(), _user(), test_authenticated_shell_has_clock_sidebar_dropdown_and_logout_modal(), test_job_status_labels_are_english_only() (+2 more)

### Community 58 - "test_roster.py"
Cohesion: 0.24
Nodes (6): _make_personnel(), _make_user(), _seed_shifts(), TestRosterModel, TestRosterServices, TestRosterViews

### Community 60 - "test_roster_excel.py"
Cohesion: 0.12
Nodes (10): _commit_roster_rows(), export_roster_xlsx(), generate_roster_template(), _parse_excel_date(), _row_number(), _validate_roster_rows(), RosterImportTemplateView, _make_user() (+2 more)

### Community 62 - "environment"
Cohesion: 0.05
Nodes (44): context, dockerfile, target, command, condition, environment, healthcheck, image (+36 more)

### Community 72 - "accounts/forms.py"
Cohesion: 0.12
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 73 - "accounts/models.py"
Cohesion: 0.14
Nodes (4): UserAdmin, Command, Meta, Permission

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 76 - "compress_image"
Cohesion: 0.14
Nodes (9): ProfileView, compress_image(), _encode(), _flatten_to_rgb(), image_bytes(), test_compress_rejects_corrupt_payload(), test_compress_rejects_unsupported_format(), test_compress_resizes_and_returns_jpeg() (+1 more)

### Community 77 - "test_master_personnel.py"
Cohesion: 0.19
Nodes (20): make_personnel(), make_role(), manager(), test_create_personnel(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_filter_by_inactive_status(), test_filter_by_type() (+12 more)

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

### Community 85 - "jobs/views.py"
Cohesion: 0.05
Nodes (23): compute_completion_percent(), search_jobs(), JobForm, JobMaterialAddForm, JobStatusForm, JobToolAddForm, Job, Meta (+15 more)

### Community 86 - "AuditLog"
Cohesion: 0.18
Nodes (4): AuditLogAdmin, Action, AuditLog, Meta

### Community 92 - "test_master_material.py"
Cohesion: 0.16
Nodes (15): Material, Meta, commit(), make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code() (+7 more)

### Community 93 - "test_importer_framework.py"
Cohesion: 0.11
Nodes (26): generate_template_workbook(), parse_and_validate_workbook(), _populate_instructions_sheet(), run_atomic_import(), sanitize_excel_cell(), ColumnSpec, TemplateSpec, _make_xlsx() (+18 more)

### Community 94 - "create_functional_location"
Cohesion: 0.17
Nodes (6): create_functional_location(), _floc_snapshot(), EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView, PersonnelCreateView

### Community 95 - "exporters.py"
Cohesion: 0.09
Nodes (17): _export_equipment(), _export_floc(), export_master_response(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool() (+9 more)

### Community 96 - "master/views.py"
Cohesion: 0.09
Nodes (16): set_equipment_active(), set_functional_location_active(), set_job_template_active(), set_tool_active(), EquipmentListView, EquipmentToggleActiveView, FunctionalLocationListView, FunctionalLocationToggleActiveView (+8 more)

### Community 97 - "User"
Cohesion: 0.10
Nodes (14): Role, Theme, User, create_role(), create_user(), delete_role(), ensure_super_admin_floor(), _is_active_super_admin() (+6 more)

### Community 101 - "master/models.py"
Cohesion: 0.11
Nodes (11): Migration, add_job_material(), _copy_template_checklists(), Migration, Equipment, Meta, JobTemplate, Meta (+3 more)

### Community 105 - "test_dashboard.py"
Cohesion: 0.14
Nodes (10): _job(), _shift(), test_dashboard_summary_api(), test_publish_dashboard_event_noop_without_redis(), test_snapshot_counts_completion_carried_and_readiness(), test_snapshot_empty_scope_completion_none(), test_snapshot_includes_personnel_for_active_shift(), test_supervisor_dashboard_renders() (+2 more)

### Community 106 - "django_db"
Cohesion: 0.18
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 107 - "JobTemplateFormMixin"
Cohesion: 0.24
Nodes (6): create_job_template(), _job_template_snapshot(), update_job_template(), JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.12
Nodes (15): ImportBatch, Meta, Status, record_import_batch(), ImportResult, FunctionalLocation, Meta, import_roster_xlsx() (+7 more)

### Community 109 - "JobTemplate"
Cohesion: 0.13
Nodes (13): JobTemplateMaterial, Meta, JobTemplateTool, Meta, formset_mgmt(), make_role(), manager(), test_create_rejects_non_positive_qty() (+5 more)

### Community 110 - "test_home_overview.py"
Cohesion: 0.43
Nodes (5): _job(), _shift(), test_home_aggregates_todays_jobs(), test_home_counts_only_active_personnel(), _user()

### Community 111 - "Any"
Cohesion: 0.43
Nodes (5): _commit_job_rows(), import_jobs_xlsx(), _parse_date(), _parse_positive_decimal(), _validate_job_rows()

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.12
Nodes (16): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+8 more)

### Community 113 - "test_jobs.py"
Cohesion: 0.14
Nodes (9): Attachment, Meta, generate_job_number(), JobConflictError, _make_png_bytes(), _make_user(), _seed_basics(), TestJobServices (+1 more)

### Community 115 - "importer/services.py"
Cohesion: 0.14
Nodes (8): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet(), SheetSpec

### Community 116 - "master_importers.py"
Cohesion: 0.22
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "Personnel"
Cohesion: 0.16
Nodes (8): Personnel, Meta, Type, create_personnel(), set_personnel_active(), _snapshot(), update_personnel(), PersonnelToggleActiveView

### Community 118 - "jobs/carry_over.py"
Cohesion: 0.21
Nodes (7): generate_job_template(), create_job(), JobImportTemplateView, _make_user(), _seed_shifts_and_masters(), TestCarryOverAndKPIs, TestPendingSearchImportViews

### Community 119 - "settings_views.py"
Cohesion: 0.21
Nodes (3): SystemSettingForm, Meta, SystemSettingView

### Community 122 - "record"
Cohesion: 0.09
Nodes (10): AuditConfig, client_ip(), record(), log_login(), log_login_failed(), log_logout(), _snapshot(), update_settings() (+2 more)

### Community 123 - "fixture"
Cohesion: 0.16
Nodes (16): make_equipment(), make_role(), manager(), test_create_equipment_with_optional_fields_and_audit(), test_create_equipment_without_optional_fields(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+8 more)

### Community 126 - "RosterEntry"
Cohesion: 0.12
Nodes (7): RosterCellForm, ShiftAssignForm, RosterEntry, Meta, ShiftCode, RosterConflictError, test_my_schedule_shows_personnel_shifts_and_hours()

### Community 127 - "environment"
Cohesion: 0.18
Nodes (11): command, environment, image, restart, volumes, PGTZ, POSTGRES_DB, POSTGRES_INITDB_ARGS (+3 more)

### Community 128 - "scheduler"
Cohesion: 0.22
Nodes (10): condition, db, redis, condition, depends_on, env_file, restart, volumes (+2 more)

### Community 129 - "Personnel"
Cohesion: 0.15
Nodes (14): assign_personnel_to_shift(), bulk_fill_roster(), copy_previous_week(), get_grid_data(), get_my_schedule_data(), get_shift_board_data(), remove_personnel_from_shift(), replace_personnel_in_shift() (+6 more)

### Community 130 - "services"
Cohesion: 0.25
Nodes (7): name, command, image, restart, volumes, services, redis

### Community 131 - "environment"
Cohesion: 0.48
Nodes (7): DJANGO_SETTINGS_MODULE, POSTGRES_HOST, POSTGRES_PORT, REDIS_URL, TZ, environment, environment

### Community 132 - "UpdateView"
Cohesion: 0.15
Nodes (6): update_functional_location(), EquipmentUpdateView, FunctionalLocationUpdateView, MaterialUpdateView, PersonnelUpdateView, ShiftUpdateView

### Community 134 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, interval, retries, test, timeout, healthcheck

### Community 135 - "operational_date"
Cohesion: 0.09
Nodes (15): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), _job_slot_snapshot(), reactivate_pending_job() (+7 more)

### Community 136 - "roster/views.py"
Cohesion: 0.06
Nodes (19): CopyPreviousWeekForm, RosterBulkFillForm, ShiftRemoveForm, ShiftReplaceForm, parse_date_param(), _grid_redirect(), MyScheduleView, RosterBulkFillView (+11 more)

### Community 137 - "nginx"
Cohesion: 0.33
Nodes (6): depends_on, image, ports, restart, volumes, nginx

### Community 140 - "volumes"
Cohesion: 0.33
Nodes (6): volumes, backups, media, pgdata, redisdata, static

### Community 143 - "test_dashboard_display.py"
Cohesion: 0.17
Nodes (19): revoke_display_token(), rotate_display_token(), _freeze_display_now(), _shift(), test_dashboard_snapshot_query_count_bounded_no_n_plus_one(), test_public_display_login_mode_blocks_anonymous(), test_public_display_token_mode_and_rotation(), test_public_summary_50_requests_under_300ms_avg() (+11 more)

### Community 144 - "dashboard/services.py"
Cohesion: 0.12
Nodes (7): health(), home(), ui_catalog(), dashboard_snapshot(), _personnel_by_shift(), _readiness_percent(), _status_counts()

### Community 146 - "create_tool"
Cohesion: 0.22
Nodes (5): create_tool(), _tool_snapshot(), update_tool(), ToolCreateView, ToolUpdateView

### Community 147 - "build"
Cohesion: 0.60
Nodes (5): context, dockerfile, target, build, build

### Community 148 - "web"
Cohesion: 0.40
Nodes (5): web, env_file, expose, restart, volumes

### Community 149 - "ui.js"
Cohesion: 0.32
Nodes (4): enhanceSelect(), initSearchSelects(), initTooltips(), tooltipLabel()

### Community 158 - "test_audit.py"
Cohesion: 0.22
Nodes (3): test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 165 - "datatables.js"
Cohesion: 0.60
Nodes (5): cleanPlaceholder(), filterParams(), initDataTables(), initTable(), rowToCells()

## Knowledge Gaps
- **69 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `django_db`, `Personnel`, `user_views.py`, `test_master_shifts.py`, `test_throttle.py`, `test_profile.py`, `operational_date`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `import_master_workbook`, `test_audit_ui.py`, `test_roles_ui.py`, `test_dashboard_display.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `test_audit.py`, `importer/views.py`, `test_roster.py`, `test_roster_excel.py`, `accounts/forms.py`, `accounts/models.py`, `compress_image`, `test_master_personnel.py`, `test_master_material.py`, `test_dashboard.py`, `ImportBatch`, `JobTemplate`, `test_home_overview.py`, `test_jobs.py`, `jobs/carry_over.py`, `fixture`, `RosterEntry`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `django_db` be split into smaller, more focused modules?**
  _Cohesion score 0.11088709677419355 - nodes in this community are weakly interconnected._
- **Why does `PermissionRequiredMixin` connect `PermissionRequiredMixin` to `user_views.py`, `UpdateView`, `test_permissions.py`, `roster/views.py`, `create_tool`, `jobs/services.py`, `set_material_active`, `JobTool`, `audit/views.py`, `test_roster_excel.py`, `jobs/views.py`, `create_functional_location`, `exporters.py`, `master/views.py`, `JobTemplateFormMixin`, `Personnel`, `jobs/carry_over.py`, `settings_views.py`, `record`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.08666666666666667 - nodes in this community are weakly interconnected._
- **Why does `SystemSetting` connect `SystemSetting` to `test_profile.py`, `AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)`, `Django conventions`, `test_dashboard_display.py`, `dashboard/services.py`, `PROGRESS.md — Sumber kebenaran progres proyek`, `importer/services.py`, `dashboard/views.py`, `test_master_tool.py`, `settings_views.py`, `record`, `test_importer_framework.py`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._