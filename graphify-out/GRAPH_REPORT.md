# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 203 files · ~213,605 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 25 file(s) not represented in the graph (top: (none) 8, .css 6, .woff2 6)

## Summary
- 1962 nodes · 4459 edges · 170 communities (92 shown, 78 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 231 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `df23923b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- django_db
- SystemSetting
- User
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
- UpdateView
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
- .get
- Business Requirements Document (BRD)
- JobMaterial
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
- roster/services.py
- PermissionRequiredMixin
- master/views.py
- user_views.py
- JobForm
- fixture
- record
- dashboard/services.py
- PermissionRequiredMixin
- JobTemplateFormMixin
- ImportBatch
- master/forms.py
- ProfileView
- importer/services.py
- PROGRESS.md — Sumber kebenaran progres proyek
- View
- importer/services.py
- master_importers.py
- exporters.py
- test_jobs_carry_over.py
- settings_views.py
- jobs/views.py
- test_ui_catalog.py
- get_settings
- Tool
- environment
- scheduler
- home
- services
- environment
- healthcheck
- Shift
- parse_date_param
- nginx
- volumes
- .opencode/opencode.json
- signals.py
- test_datatables.py
- build
- web
- ui.js
- MaterialForm
- test_roster_my_schedule.py
- Holly Shift
- test_audit.py
- test_team.py
- JobToolToggleView
- create_material
- datatables.js
- dashboard/services.py
- required_permission_for_transition
- ImportBatchListView

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 85 edges
2. `record()` - 69 edges
3. `User` - 61 edges
4. `SystemSetting` - 50 edges
5. `Personnel` - 49 edges
6. `Job` - 49 edges
7. `Shift` - 48 edges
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

## Communities (170 total, 78 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.08
Nodes (25): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+17 more)

### Community 1 - "SystemSetting"
Cohesion: 0.12
Nodes (13): Command, SystemSetting, DisplayAccessMode, DisplayMode, Meta, RetentionAction, Theme, revoke_display_token() (+5 more)

### Community 2 - "User"
Cohesion: 0.11
Nodes (13): Theme, User, create_role(), create_user(), delete_role(), ensure_super_admin_floor(), _is_active_super_admin(), reset_user_password() (+5 more)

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
Cohesion: 0.18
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

### Community 15 - "test_dashboard_display.py"
Cohesion: 0.28
Nodes (15): _freeze_display_now(), _shift(), test_dashboard_snapshot_query_count_bounded_no_n_plus_one(), test_public_summary_50_requests_under_300ms_avg(), test_public_summary_api_returns_minimal_json(), test_room_display_omits_private_reason_details(), test_room_display_partial_returns_body_fragment(), test_room_display_renders_dark_offline_layout() (+7 more)

### Community 16 - "PermissionRequiredMixin"
Cohesion: 0.08
Nodes (13): UserAdmin, RoleForm, Meta, Command, Meta, Permission, Role, permission_groups() (+5 more)

### Community 17 - "UpdateView"
Cohesion: 0.14
Nodes (7): update_personnel(), EquipmentUpdateView, FunctionalLocationUpdateView, PersonnelUpdateView, ShiftUpdateView, TeamUpdateView, ToolUpdateView

### Community 19 - "reports.py"
Cohesion: 0.23
Nodes (9): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), _sample_errors(), test_build_error_report_csv_sanitizes_formula_injection(), test_build_error_report_xlsx_sanitizes_formula_injection() (+1 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.21
Nodes (12): make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_create_tool_and_audit(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 26 - "jobs/services.py"
Cohesion: 0.09
Nodes (25): Job, Meta, Status, JobTool, Meta, _actor_or_none(), add_job_material(), add_job_tool() (+17 more)

### Community 35 - "test_master_floc.py"
Cohesion: 0.16
Nodes (16): FunctionalLocation, Meta, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission(), test_list_requires_login() (+8 more)

### Community 42 - "audit/views.py"
Cohesion: 0.13
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 53 - "dashboard/views.py"
Cohesion: 0.11
Nodes (13): _apply_frame_ancestors(), dashboard_partial(), dashboard_stream(), dashboard_summary_api(), _display_access_check(), _display_context(), _has_monitor_permission(), _parse_date() (+5 more)

### Community 55 - "importer/views.py"
Cohesion: 0.11
Nodes (4): test_authenticated_shell_has_clock_sidebar_dropdown_and_logout_modal(), test_job_status_labels_are_english_only(), test_profile_language_anchor_and_signout_uses_modal(), _user()

### Community 58 - "Material"
Cohesion: 0.11
Nodes (19): PersonnelForm, Meta, JobTemplate, Meta, JobTemplateMaterial, Meta, JobTemplateTool, Meta (+11 more)

### Community 60 - "generate_roster_template"
Cohesion: 0.18
Nodes (4): generate_roster_template(), _make_user(), _make_workbook_bytes(), TestRosterExcel

### Community 62 - "environment"
Cohesion: 0.05
Nodes (44): context, dockerfile, target, command, condition, environment, healthcheck, image (+36 more)

### Community 72 - "accounts/forms.py"
Cohesion: 0.12
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 73 - ".get"
Cohesion: 0.20
Nodes (4): JobToolAddForm, _has_perm(), JobToolAddView, PendingBacklogView

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 75 - "JobMaterial"
Cohesion: 0.10
Nodes (10): Attachment, Meta, JobAssignee, Meta, JobMaterial, Meta, JobStatusEvent, Meta (+2 more)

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

### Community 85 - "test_roster.py"
Cohesion: 0.22
Nodes (6): _make_personnel(), _make_user(), _seed_shifts(), TestRosterModel, TestRosterServices, TestRosterViews

### Community 86 - "AuditLog"
Cohesion: 0.13
Nodes (5): AuditLogAdmin, Action, AuditLog, Meta, client_ip()

### Community 92 - "test_master_material.py"
Cohesion: 0.21
Nodes (12): make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 93 - "Material"
Cohesion: 0.12
Nodes (20): parse_and_validate_workbook(), sanitize_excel_cell(), _make_xlsx(), test_atomic_import_commits_when_valid(), commit(), test_atomic_import_rejects_all_when_one_row_invalid(), commit(), test_collects_all_row_errors_including_choices_and_required() (+12 more)

### Community 94 - "roster/services.py"
Cohesion: 0.13
Nodes (13): RosterEntry, Meta, ShiftCode, assign_personnel_to_shift(), assign_team_to_shift(), bulk_fill_roster(), copy_previous_week(), remove_personnel_from_shift() (+5 more)

### Community 95 - "PermissionRequiredMixin"
Cohesion: 0.07
Nodes (17): CopyPreviousWeekForm, RosterBulkFillForm, RosterCellForm, ShiftAssignForm, ShiftRemoveForm, ShiftReplaceForm, _grid_redirect(), MyScheduleView (+9 more)

### Community 96 - "master/views.py"
Cohesion: 0.09
Nodes (17): MaterialForm, Meta, ShiftForm, Meta, TeamForm, Meta, ToolForm, Meta (+9 more)

### Community 97 - "user_views.py"
Cohesion: 0.15
Nodes (8): ResetPasswordForm, UserCreateForm, UserForm, Meta, UserCreateView, UserListView, UserPasswordResetView, UserUpdateView

### Community 98 - "JobForm"
Cohesion: 0.24
Nodes (4): JobForm, JobCreateView, JobEditView, _warn_off_roster()

### Community 101 - "fixture"
Cohesion: 0.28
Nodes (8): make_role(), manager(), viewer(), make_role(), manager(), viewer(), manager(), manager_client()

### Community 102 - "record"
Cohesion: 0.10
Nodes (20): record(), Team, Meta, create_equipment(), create_functional_location(), create_job_template(), create_team(), _equipment_snapshot() (+12 more)

### Community 105 - "dashboard/services.py"
Cohesion: 0.08
Nodes (11): _job_slot_snapshot(), reactivate_pending_job(), resolve_ending_shift(), run_carry_over(), update_handover_note(), Command, JobCarryOver, Meta (+3 more)

### Community 106 - "PermissionRequiredMixin"
Cohesion: 0.05
Nodes (23): PermissionRequiredMixin, _required_codes(), ImportBatchDetailView, ImportBatchErrorDownloadView, MasterExportView, MasterImportUploadView, MasterImportView, MasterTemplateDownloadView (+15 more)

### Community 107 - "JobTemplateFormMixin"
Cohesion: 0.44
Nodes (3): JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.16
Nodes (11): ImportBatch, Meta, Status, record_import_batch(), ImportResult, importer_user(), make_role(), test_history_views_require_master_import_permission() (+3 more)

### Community 109 - "master/forms.py"
Cohesion: 0.13
Nodes (15): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+7 more)

### Community 110 - "ProfileView"
Cohesion: 0.19
Nodes (7): ProfileForm, Meta, settings_payload(), test_invalid_refresh_interval_is_rejected(), test_photo_limit_uses_setting(), test_settings_view_requires_login(), test_update_settings_writes_audit()

### Community 111 - "importer/services.py"
Cohesion: 0.14
Nodes (13): run_atomic_import(), ColumnSpec, SheetSpec, _commit_job_rows(), import_jobs_xlsx(), _parse_date(), _parse_positive_decimal(), _validate_job_rows() (+5 more)

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.12
Nodes (16): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+8 more)

### Community 113 - "View"
Cohesion: 0.10
Nodes (10): set_equipment_active(), set_job_template_active(), set_material_active(), set_personnel_active(), EquipmentToggleActiveView, FunctionalLocationToggleActiveView, JobTemplateToggleActiveView, MaterialToggleActiveView (+2 more)

### Community 115 - "importer/services.py"
Cohesion: 0.14
Nodes (12): _add_error(), _check_file_envelope(), _check_template_version(), generate_template_workbook(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet() (+4 more)

### Community 116 - "master_importers.py"
Cohesion: 0.22
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "exporters.py"
Cohesion: 0.29
Nodes (10): _export_equipment(), _export_floc(), export_master_response(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool() (+2 more)

### Community 118 - "test_jobs_carry_over.py"
Cohesion: 0.21
Nodes (6): search_jobs(), JobSearchView, _make_user(), _seed_shifts_and_masters(), TestCarryOverAndKPIs, TestPendingSearchImportViews

### Community 119 - "settings_views.py"
Cohesion: 0.20
Nodes (5): SystemSettingForm, Meta, _snapshot(), update_settings(), SystemSettingView

### Community 120 - "jobs/views.py"
Cohesion: 0.06
Nodes (11): Migration, JobMaterialAddForm, JobStatusForm, Migration, Migration, Equipment, Meta, Personnel (+3 more)

### Community 122 - "test_ui_catalog.py"
Cohesion: 0.40
Nodes (3): test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 126 - "Tool"
Cohesion: 0.18
Nodes (7): Tool, Meta, create_tool(), set_tool_active(), _tool_snapshot(), update_tool(), ToolToggleActiveView

### Community 127 - "environment"
Cohesion: 0.18
Nodes (11): command, environment, image, restart, volumes, PGTZ, POSTGRES_DB, POSTGRES_INITDB_ARGS (+3 more)

### Community 128 - "scheduler"
Cohesion: 0.22
Nodes (10): condition, db, redis, condition, depends_on, env_file, restart, volumes (+2 more)

### Community 129 - "home"
Cohesion: 0.25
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

### Community 135 - "Shift"
Cohesion: 0.11
Nodes (15): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), Shift, Meta (+7 more)

### Community 136 - "parse_date_param"
Cohesion: 0.11
Nodes (16): get_planning_data(), export_roster_xlsx(), _calendar_layout(), _calendar_personnel(), _calendar_shift_selection(), get_grid_data(), get_my_schedule_data(), get_roster_calendar_data() (+8 more)

### Community 137 - "nginx"
Cohesion: 0.33
Nodes (6): depends_on, image, ports, restart, volumes, nginx

### Community 140 - "volumes"
Cohesion: 0.33
Nodes (6): volumes, backups, media, pgdata, redisdata, static

### Community 143 - "signals.py"
Cohesion: 0.24
Nodes (4): AuditConfig, log_login(), log_login_failed(), log_logout()

### Community 145 - "test_datatables.py"
Cohesion: 0.36
Nodes (6): test_audit_datatables_uses_existing_filters(), test_datatable_assets_are_self_hosted(), test_job_search_datatables_returns_filtered_rows(), test_master_datatables_requires_permission(), test_master_datatables_returns_paginated_json_rows(), _user()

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
Cohesion: 0.12
Nodes (8): create_personnel(), _snapshot(), EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView, PersonnelCreateView, TeamCreateView, ToolCreateView

### Community 156 - "Holly Shift"
Cohesion: 0.20
Nodes (9): Commands, Documentation, Features Implemented, Holly Shift, Key Routes, Layout, Quick start, Stack (+1 more)

### Community 157 - "test_audit.py"
Cohesion: 0.22
Nodes (3): test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 159 - "test_team.py"
Cohesion: 0.43
Nodes (6): test_assign_team_to_shift_snapshot_skip_and_overwrite(), test_roster_team_assign_view_posts_and_redirects(), test_team_crud_enforces_one_primary_team_per_personnel(), test_team_toggle_active_soft_deactivates(), test_team_views_enforce_permissions(), _user()

### Community 162 - "create_material"
Cohesion: 0.29
Nodes (4): create_material(), _material_snapshot(), update_material(), MaterialUpdateView

### Community 165 - "datatables.js"
Cohesion: 0.60
Nodes (5): cleanPlaceholder(), filterParams(), initDataTables(), initTable(), rowToCells()

### Community 167 - "dashboard/services.py"
Cohesion: 0.13
Nodes (17): dashboard_snapshot(), _personnel_by_shift(), publish_dashboard_event(), _readiness_percent(), _redis_client(), _status_counts(), compute_completion_percent(), _job() (+9 more)

## Knowledge Gaps
- **78 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `django_db`, `test_master_shifts.py`, `test_throttle.py`, `test_profile.py`, `Shift`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `import_master_workbook`, `test_audit_ui.py`, `test_roles_ui.py`, `test_dashboard_display.py`, `PermissionRequiredMixin`, `test_datatables.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `test_roster_my_schedule.py`, `jobs/services.py`, `test_audit.py`, `test_team.py`, `test_master_floc.py`, `dashboard/services.py`, `importer/views.py`, `Material`, `generate_roster_template`, `accounts/forms.py`, `compress_image`, `test_master_personnel.py`, `test_roster.py`, `test_master_material.py`, `roster/services.py`, `user_views.py`, `ImportBatch`, `ProfileView`, `test_jobs_carry_over.py`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `django_db` be split into smaller, more focused modules?**
  _Cohesion score 0.07681365576102418 - nodes in this community are weakly interconnected._
- **Why does `PermissionRequiredMixin` connect `PermissionRequiredMixin` to `test_permissions.py`, `PermissionRequiredMixin`, `UpdateView`, `MaterialForm`, `JobToolToggleView`, `create_material`, `ImportBatchListView`, `audit/views.py`, `.get`, `JobMaterial`, `PermissionRequiredMixin`, `master/views.py`, `user_views.py`, `JobForm`, `dashboard/services.py`, `JobTemplateFormMixin`, `View`, `test_jobs_carry_over.py`, `settings_views.py`, `jobs/views.py`, `Tool`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.11594202898550725 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `User`, `parse_date_param`, `signals.py`, `UpdateView`, `MaterialForm`, `jobs/services.py`, `test_audit.py`, `create_material`, `accounts/forms.py`, `compress_image`, `AuditLog`, `roster/services.py`, `dashboard/services.py`, `PermissionRequiredMixin`, `ImportBatch`, `importer/services.py`, `View`, `importer/services.py`, `settings_views.py`, `jobs/views.py`, `Tool`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._