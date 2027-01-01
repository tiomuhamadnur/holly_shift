# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 203 files · ~212,826 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 25 file(s) not represented in the graph (top: (none) 8, .css 6, .woff2 6)

## Summary
- 1956 nodes · 4442 edges · 165 communities (91 shown, 74 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 231 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `acef6536`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- django_db
- seed_settings.py
- accounts/forms.py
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
- test_dashboard_display.py
- PermissionRequiredMixin
- User
- test_auth.py
- reports.py
- test_accounts.py
- base.py
- test_master_tool.py
- permission_codes
- test_health.py
- test_jobs.py
- AccountsConfig
- CoreConfig
- DashboardConfig
- ImporterConfig
- JobsConfig
- MasterConfig
- RosterConfig
- test_master_floc.py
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
- Material
- generate_roster_template
- environment
- accounts/forms.py
- accounts/models.py
- Business Requirements Document (BRD)
- jobs/models.py
- compress_image
- test_master_personnel.py
- Django conventions
- UI design system - "Futuristic Clean"
- Excel import/export
- Shift domain rules (summary of BRD section 8; BRD wins on conflict)
- Security Checklist — Phase 1
- Session handoff
- Testing standards
- test_roster.py
- AuditLog
- 0002_shift.py
- test_master_material.py
- Material
- set_roster_cell
- PermissionRequiredMixin
- master/views.py
- jobs/services.py
- JobForm
- View
- record
- dashboard/services.py
- jobs/views.py
- JobTemplateFormMixin
- ImportBatch
- master/forms.py
- ProfileView
- jobs/excel.py
- PROGRESS.md — Sumber kebenaran progres proyek
- Job
- importer/services.py
- master_importers.py
- exporters.py
- _make_user
- settings_views.py
- django_db_models_deletion
- test_ui_catalog.py
- get_settings
- FunctionalLocation
- environment
- scheduler
- home
- services
- environment
- healthcheck
- test_jobs_carry_over.py
- roster/services.py
- nginx
- volumes
- .opencode/opencode.json
- signals.py
- PermissionRequiredMixin
- test_datatables.py
- Tool
- build
- web
- ui.js
- MaterialForm
- RosterEntry
- Holly Shift
- test_audit.py
- ProfileView
- datatables.js

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 85 edges
2. `record()` - 69 edges
3. `User` - 61 edges
4. `SystemSetting` - 50 edges
5. `Job` - 49 edges
6. `Shift` - 48 edges
7. `Personnel` - 47 edges
8. `Role` - 44 edges
9. `ImportErrorItem` - 39 edges
10. `Permission` - 38 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `5. DO` --references--> `SystemSetting`  [INFERRED]
  AGENTS.md → apps/core/models.py
- `7. Architecture rules` --references--> `SystemSetting`  [INFERRED]
  AGENTS.md → apps/core/models.py
- `Settings` --references--> `SystemSetting`  [INFERRED]
  .opencode/skills/django-conventions/SKILL.md → apps/core/models.py
- `Key Routes` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py

## Import Cycles
- None detected.

## Communities (165 total, 74 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.16
Nodes (16): make_equipment(), make_role(), manager(), test_create_equipment_with_optional_fields_and_audit(), test_create_equipment_without_optional_fields(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+8 more)

### Community 2 - "accounts/forms.py"
Cohesion: 0.12
Nodes (8): ResetPasswordForm, UserCreateForm, UserForm, Meta, UserCreateView, UserListView, UserPasswordResetView, UserUpdateView

### Community 3 - "opencode.json"
Cohesion: 0.40
Nodes (4): autoupdate, permissions, $schema, share

### Community 4 - "test_master_shifts.py"
Cohesion: 0.18
Nodes (13): make_role(), make_shift(), manager(), test_list_denies_without_permission(), test_list_requires_login(), test_list_shows_shifts(), test_search_matches_code(), test_seed_creates_four_shifts() (+5 more)

### Community 5 - "test_throttle.py"
Cohesion: 0.15
Nodes (12): EmailOrUsernameBackend, is_locked(), _key(), register_failure(), reset_failures(), clear_cache(), test_five_failures_lock_the_identifier(), test_lockout_is_per_ip() (+4 more)

### Community 6 - "test_profile.py"
Cohesion: 0.11
Nodes (9): ForcePasswordChangeMiddleware, UserLanguageMiddleware, media_root(), test_profile_form_rejects_oversize_file(), test_profile_requires_login(), test_uploaded_photo_is_compressed(), test_user_language_middleware_activates_saved_language(), upload() (+1 more)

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
Cohesion: 0.14
Nodes (5): set_temporary_password(), test_rejects_disallowed_file_extensions(), test_set_temporary_password_hashes_and_flags(), test_set_temporary_password_rejects_weak(), user()

### Community 11 - "AGENTS.md — Shift Management System (READ FIRST, EVERY SESSION)"
Cohesion: 0.11
Nodes (18): 0. Project in one paragraph, 10. Vibe-coding best practices, 11. UI/UX (summary; details in `ui-design-system` skill), 12. Data & domain invariants (summary; details in `shift-domain-rules` skill), 13. Definition of Done, 14. Git conventions, 15. When blocked or unsure, 1. SESSION START (mandatory, in this order) (+10 more)

### Community 12 - "import_master_workbook"
Cohesion: 0.19
Nodes (14): export_master_workbook(), import_master_workbook(), MasterImportUploadView, _make_role(), _make_workbook(), test_export_all_remaining_master_keys(), test_export_master_sanitizes_formula_injection(), test_import_equipment_material_tool_and_template_three_sheets() (+6 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (10): make_log(), test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action(), test_filter_by_username(), test_filter_dates_use_jakarta_time(), test_pagination_splits_entries() (+2 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (3): admin_client(), seeded(), test_role_list_requires_login()

### Community 15 - "test_dashboard_display.py"
Cohesion: 0.16
Nodes (21): revoke_display_token(), rotate_display_token(), _freeze_display_now(), _shift(), test_dashboard_snapshot_query_count_bounded_no_n_plus_one(), test_public_display_login_mode_blocks_anonymous(), test_public_display_token_mode_and_rotation(), test_public_summary_50_requests_under_300ms_avg() (+13 more)

### Community 16 - "PermissionRequiredMixin"
Cohesion: 0.11
Nodes (14): RoleForm, Meta, Role, permission_groups(), RoleCreateView, RoleDeleteView, RoleFormContextMixin, RoleListView (+6 more)

### Community 17 - "User"
Cohesion: 0.13
Nodes (8): Theme, User, create_user(), ensure_super_admin_floor(), _is_active_super_admin(), reset_user_password(), update_user(), _user_snapshot()

### Community 19 - "reports.py"
Cohesion: 0.14
Nodes (11): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), ImportBatchErrorDownloadView, MasterTemplateDownloadView, _sample_errors() (+3 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.21
Nodes (12): make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_create_tool_and_audit(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 26 - "test_jobs.py"
Cohesion: 0.16
Nodes (9): add_job_material(), add_job_tool(), compute_readiness_percent(), generate_job_number(), _make_png_bytes(), _make_user(), _seed_basics(), TestJobServices (+1 more)

### Community 35 - "test_master_floc.py"
Cohesion: 0.12
Nodes (21): Migration, Migration, Migration, Migration, Migration, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code() (+13 more)

### Community 42 - "audit/views.py"
Cohesion: 0.13
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 53 - "dashboard/views.py"
Cohesion: 0.11
Nodes (13): _apply_frame_ancestors(), dashboard_partial(), dashboard_stream(), dashboard_summary_api(), _display_access_check(), _display_context(), _has_monitor_permission(), _parse_date() (+5 more)

### Community 55 - "importer/views.py"
Cohesion: 0.09
Nodes (10): test_assign_team_to_shift_snapshot_skip_and_overwrite(), test_roster_team_assign_view_posts_and_redirects(), test_team_crud_enforces_one_primary_team_per_personnel(), test_team_toggle_active_soft_deactivates(), test_team_views_enforce_permissions(), _user(), test_authenticated_shell_has_clock_sidebar_dropdown_and_logout_modal(), test_job_status_labels_are_english_only() (+2 more)

### Community 58 - "Material"
Cohesion: 0.10
Nodes (19): PersonnelForm, Meta, JobTemplate, Meta, JobTemplateMaterial, Meta, JobTemplateTool, Meta (+11 more)

### Community 60 - "generate_roster_template"
Cohesion: 0.21
Nodes (5): generate_roster_template(), import_roster_xlsx(), _make_user(), _make_workbook_bytes(), TestRosterExcel

### Community 62 - "environment"
Cohesion: 0.05
Nodes (44): context, dockerfile, target, command, condition, environment, healthcheck, image (+36 more)

### Community 72 - "accounts/forms.py"
Cohesion: 0.15
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 73 - "accounts/models.py"
Cohesion: 0.14
Nodes (4): UserAdmin, Command, Meta, Permission

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 75 - "jobs/models.py"
Cohesion: 0.12
Nodes (10): Attachment, Meta, JobAssignee, Meta, JobMaterial, Meta, JobTool, Meta (+2 more)

### Community 76 - "compress_image"
Cohesion: 0.23
Nodes (8): compress_image(), _encode(), _flatten_to_rgb(), image_bytes(), test_compress_rejects_corrupt_payload(), test_compress_rejects_unsupported_format(), test_compress_resizes_and_returns_jpeg(), test_compress_respects_byte_budget()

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

### Community 85 - "test_roster.py"
Cohesion: 0.22
Nodes (6): _make_personnel(), _make_user(), _seed_shifts(), TestRosterModel, TestRosterServices, TestRosterViews

### Community 86 - "AuditLog"
Cohesion: 0.13
Nodes (5): AuditLogAdmin, Action, AuditLog, Meta, client_ip()

### Community 92 - "test_master_material.py"
Cohesion: 0.14
Nodes (17): make_role(), manager(), viewer(), make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code() (+9 more)

### Community 93 - "Material"
Cohesion: 0.10
Nodes (26): generate_template_workbook(), parse_and_validate_workbook(), _populate_instructions_sheet(), run_atomic_import(), sanitize_excel_cell(), TemplateSpec, generate_job_template(), _make_xlsx() (+18 more)

### Community 94 - "set_roster_cell"
Cohesion: 0.18
Nodes (9): assign_personnel_to_shift(), assign_team_to_shift(), bulk_fill_roster(), copy_previous_week(), remove_personnel_from_shift(), replace_personnel_in_shift(), set_roster_cell(), _snapshot() (+1 more)

### Community 95 - "PermissionRequiredMixin"
Cohesion: 0.08
Nodes (12): RosterBulkFillForm, RosterCellForm, ShiftAssignForm, ShiftRemoveForm, ShiftReplaceForm, RosterConflictError, RosterCellUpdateView, RosterShiftAssignView (+4 more)

### Community 96 - "master/views.py"
Cohesion: 0.08
Nodes (16): ImportBatchListView, EquipmentListView, EquipmentUpdateView, FunctionalLocationListView, FunctionalLocationUpdateView, JobTemplateListView, MasterListMixin, MaterialListView (+8 more)

### Community 97 - "jobs/services.py"
Cohesion: 0.16
Nodes (10): JobStatusEvent, Meta, _actor_or_none(), find_off_roster_personnel(), _save_attachments(), _snapshot(), toggle_material_ready(), toggle_tool_ready() (+2 more)

### Community 98 - "JobForm"
Cohesion: 0.24
Nodes (4): JobForm, JobCreateView, JobEditView, _warn_off_roster()

### Community 101 - "View"
Cohesion: 0.10
Nodes (10): set_functional_location_active(), set_job_template_active(), set_tool_active(), EquipmentToggleActiveView, FunctionalLocationToggleActiveView, JobTemplateToggleActiveView, MaterialToggleActiveView, PersonnelToggleActiveView (+2 more)

### Community 102 - "record"
Cohesion: 0.08
Nodes (24): record(), Equipment, Meta, Personnel, Meta, Type, Team, Meta (+16 more)

### Community 105 - "dashboard/services.py"
Cohesion: 0.13
Nodes (17): dashboard_snapshot(), _personnel_by_shift(), publish_dashboard_event(), _readiness_percent(), _redis_client(), _status_counts(), compute_completion_percent(), _job() (+9 more)

### Community 106 - "jobs/views.py"
Cohesion: 0.06
Nodes (18): JobMaterialAddForm, JobStatusForm, JobToolAddForm, required_permission_for_transition(), _has_perm(), JobAttachmentView, JobDetailView, JobImportTemplateView (+10 more)

### Community 107 - "JobTemplateFormMixin"
Cohesion: 0.24
Nodes (6): create_job_template(), _job_template_snapshot(), update_job_template(), JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.18
Nodes (11): ImportBatch, Meta, Status, record_import_batch(), ImportResult, importer_user(), make_role(), test_history_views_require_master_import_permission() (+3 more)

### Community 109 - "master/forms.py"
Cohesion: 0.08
Nodes (20): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+12 more)

### Community 110 - "ProfileView"
Cohesion: 0.19
Nodes (7): ProfileForm, Meta, settings_payload(), test_invalid_refresh_interval_is_rejected(), test_photo_limit_uses_setting(), test_settings_view_requires_login(), test_update_settings_writes_audit()

### Community 111 - "jobs/excel.py"
Cohesion: 0.18
Nodes (10): ColumnSpec, _commit_job_rows(), import_jobs_xlsx(), _parse_date(), _parse_positive_decimal(), _validate_job_rows(), _commit_roster_rows(), _parse_excel_date() (+2 more)

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.12
Nodes (16): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+8 more)

### Community 113 - "Job"
Cohesion: 0.17
Nodes (6): search_jobs(), Job, Meta, Status, JobConflictError, JobSearchView

### Community 115 - "importer/services.py"
Cohesion: 0.17
Nodes (8): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet(), SheetSpec

### Community 116 - "master_importers.py"
Cohesion: 0.22
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "exporters.py"
Cohesion: 0.26
Nodes (11): _export_equipment(), _export_floc(), export_master_response(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool() (+3 more)

### Community 118 - "_make_user"
Cohesion: 0.36
Nodes (5): create_job(), _make_user(), _seed_shifts_and_masters(), TestCarryOverAndKPIs, TestPendingSearchImportViews

### Community 119 - "settings_views.py"
Cohesion: 0.12
Nodes (11): SystemSettingForm, Meta, SystemSetting, DisplayAccessMode, DisplayMode, Meta, RetentionAction, Theme (+3 more)

### Community 120 - "django_db_models_deletion"
Cohesion: 0.11
Nodes (9): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+1 more)

### Community 122 - "test_ui_catalog.py"
Cohesion: 0.22
Nodes (6): test_referenced_equipment_and_floc_protected_by_job_template(), test_referenced_floc_cannot_be_deleted(), test_referenced_material_and_tool_cannot_be_deleted(), test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 126 - "FunctionalLocation"
Cohesion: 0.24
Nodes (5): FunctionalLocation, Meta, create_functional_location(), _floc_snapshot(), update_functional_location()

### Community 127 - "environment"
Cohesion: 0.18
Nodes (11): command, environment, image, restart, volumes, PGTZ, POSTGRES_DB, POSTGRES_INITDB_ARGS (+3 more)

### Community 128 - "scheduler"
Cohesion: 0.22
Nodes (10): condition, db, redis, condition, depends_on, env_file, restart, volumes (+2 more)

### Community 129 - "home"
Cohesion: 0.16
Nodes (3): health(), home(), ui_catalog()

### Community 130 - "services"
Cohesion: 0.25
Nodes (7): name, command, image, restart, volumes, services, redis

### Community 131 - "environment"
Cohesion: 0.48
Nodes (7): DJANGO_SETTINGS_MODULE, POSTGRES_HOST, POSTGRES_PORT, REDIS_URL, TZ, environment, environment

### Community 134 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, interval, retries, test, timeout, healthcheck

### Community 135 - "test_jobs_carry_over.py"
Cohesion: 0.05
Nodes (25): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), _job_slot_snapshot(), reactivate_pending_job() (+17 more)

### Community 136 - "roster/services.py"
Cohesion: 0.11
Nodes (13): get_planning_data(), export_roster_xlsx(), _calendar_layout(), _calendar_personnel(), _calendar_shift_selection(), get_grid_data(), get_my_schedule_data(), get_roster_calendar_data() (+5 more)

### Community 137 - "nginx"
Cohesion: 0.33
Nodes (6): depends_on, image, ports, restart, volumes, nginx

### Community 140 - "volumes"
Cohesion: 0.33
Nodes (6): volumes, backups, media, pgdata, redisdata, static

### Community 143 - "signals.py"
Cohesion: 0.24
Nodes (4): AuditConfig, log_login(), log_login_failed(), log_logout()

### Community 144 - "PermissionRequiredMixin"
Cohesion: 0.06
Nodes (17): PermissionRequiredMixin, _required_codes(), ImportBatchDetailView, MasterImportView, JobPlanningView, CopyPreviousWeekForm, _grid_redirect(), MyScheduleView (+9 more)

### Community 145 - "test_datatables.py"
Cohesion: 0.36
Nodes (6): test_audit_datatables_uses_existing_filters(), test_datatable_assets_are_self_hosted(), test_job_search_datatables_returns_filtered_rows(), test_master_datatables_requires_permission(), test_master_datatables_returns_paginated_json_rows(), _user()

### Community 146 - "Tool"
Cohesion: 0.28
Nodes (5): Tool, Meta, create_tool(), _tool_snapshot(), update_tool()

### Community 147 - "build"
Cohesion: 0.60
Nodes (5): context, dockerfile, target, build, build

### Community 148 - "web"
Cohesion: 0.40
Nodes (5): web, env_file, expose, restart, volumes

### Community 149 - "ui.js"
Cohesion: 0.31
Nodes (5): enhanceMultiSelect(), enhanceSelect(), initSearchSelects(), initTooltips(), tooltipLabel()

### Community 151 - "MaterialForm"
Cohesion: 0.10
Nodes (10): create_material(), _material_snapshot(), update_material(), EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView, MaterialUpdateView, PersonnelCreateView (+2 more)

### Community 152 - "RosterEntry"
Cohesion: 0.20
Nodes (4): RosterEntry, Meta, ShiftCode, test_my_schedule_shows_personnel_shifts_and_hours()

### Community 156 - "Holly Shift"
Cohesion: 0.20
Nodes (9): Commands, Documentation, Features Implemented, Holly Shift, Key Routes, Layout, Quick start, Stack (+1 more)

### Community 157 - "test_audit.py"
Cohesion: 0.22
Nodes (3): test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 165 - "datatables.js"
Cohesion: 0.60
Nodes (5): cleanPlaceholder(), filterParams(), initDataTables(), initTable(), rowToCells()

## Knowledge Gaps
- **74 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PermissionRequiredMixin` connect `PermissionRequiredMixin` to `master/views.py`, `accounts/forms.py`, `JobForm`, `View`, `test_jobs_carry_over.py`, `test_permissions.py`, `audit/views.py`, `jobs/views.py`, `import_master_workbook`, `JobTemplateFormMixin`, `PermissionRequiredMixin`, `Job`, `reports.py`, `exporters.py`, `settings_views.py`, `MaterialForm`, `PermissionRequiredMixin`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/forms.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11576354679802955 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `django_db`, `accounts/forms.py`, `test_master_shifts.py`, `test_throttle.py`, `test_profile.py`, `test_jobs_carry_over.py`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `import_master_workbook`, `test_audit_ui.py`, `test_roles_ui.py`, `test_dashboard_display.py`, `test_datatables.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `RosterEntry`, `test_jobs.py`, `test_audit.py`, `ProfileView`, `test_master_floc.py`, `importer/views.py`, `Material`, `generate_roster_template`, `accounts/forms.py`, `accounts/models.py`, `test_master_personnel.py`, `test_roster.py`, `test_master_material.py`, `dashboard/services.py`, `ImportBatch`, `ProfileView`, `_make_user`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_profile.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1067193675889328 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `test_jobs_carry_over.py`, `roster/services.py`, `signals.py`, `PermissionRequiredMixin`, `User`, `Tool`, `MaterialForm`, `test_jobs.py`, `test_audit.py`, `ProfileView`, `accounts/forms.py`, `AuditLog`, `set_roster_cell`, `jobs/services.py`, `View`, `jobs/views.py`, `JobTemplateFormMixin`, `ImportBatch`, `jobs/excel.py`, `importer/services.py`, `_make_user`, `settings_views.py`, `FunctionalLocation`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._