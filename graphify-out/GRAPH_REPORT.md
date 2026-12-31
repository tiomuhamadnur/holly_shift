# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 189 files · ~199,939 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 8, .woff2 6, .css 3)

## Summary
- 1832 nodes · 4086 edges · 158 communities (85 shown, 73 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 220 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d1d6a81e`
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
- Role
- core/views.py
- test_auth.py
- reports.py
- test_accounts.py
- base.py
- test_master_tool.py
- permission_codes
- test_health.py
- View
- AccountsConfig
- CoreConfig
- DashboardConfig
- ImporterConfig
- JobsConfig
- MasterConfig
- RosterConfig
- Material
- accounts/migrations/0001_initial.py
- 0002_role_is_super_admin.py
- audit/migrations/0001_initial.py
- core/migrations/0001_initial.py
- master/migrations/0001_initial.py
- audit/views.py
- docker/entrypoint.sh
- scheduler/entrypoint.sh
- dashboard/services.py
- django_urls
- test_roster.py
- test_roster_excel.py
- environment
- accounts/forms.py
- Holly Shift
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
- test_dashboard.py
- roster/services.py
- 0002_shift.py
- test_master_material.py
- test_importer_framework.py
- CreateView
- exporters.py
- master/views.py
- User
- pytest
- PermissionRequiredMixin
- django_db_models_deletion
- JobTemplateFormMixin
- ImportBatch
- master/models.py
- importer/services.py
- record
- PROGRESS.md — Sumber kebenaran progres proyek
- jobs/views.py
- test_settings.py
- Attachment
- master_importers.py
- Tool
- operational_date
- get_settings
- SystemSettingView
- JobForm
- record
- test_master_equipment.py
- create_job
- environment
- scheduler
- RosterEntry
- services
- environment
- accounts/models.py
- seed_shifts.py
- healthcheck
- importer/views.py
- roster/views.py
- nginx
- volumes
- jobs/excel.py
- create_personnel
- build
- web
- ui.js
- test_ui_revision.py
- UserPasswordResetView
- RosterBulkFillForm
- set_job_template_active
- set_tool_active
- set_material_active
- set_functional_location_active
- set_personnel_active

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 80 edges
2. `record()` - 65 edges
3. `User` - 58 edges
4. `Job` - 46 edges
5. `Shift` - 44 edges
6. `Personnel` - 43 edges
7. `Role` - 41 edges
8. `ImportErrorItem` - 39 edges
9. `RosterEntry` - 38 edges
10. `Material` - 37 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `Models` --references--> `Attachment`  [INFERRED]
  .opencode/skills/django-conventions/SKILL.md → apps/jobs/models.py
- `Settings` --references--> `SystemSetting`  [INFERRED]
  .opencode/skills/django-conventions/SKILL.md → apps/core/models.py
- `Key Routes` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `ImportBatch`  [INFERRED]
  PROGRESS.md → apps/importer/models.py

## Import Cycles
- None detected.

## Communities (158 total, 73 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.17
Nodes (17): Migration, Migration, Migration, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+9 more)

### Community 1 - "SystemSetting"
Cohesion: 0.11
Nodes (9): 5. DO, 7. Architecture rules, SystemSetting, DisplayMode, Meta, RetentionAction, Theme, _snapshot() (+1 more)

### Community 2 - "user_views.py"
Cohesion: 0.15
Nodes (7): ResetPasswordForm, UserCreateForm, UserForm, Meta, UserCreateView, UserListView, UserUpdateView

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
Cohesion: 0.12
Nodes (16): 0. Project in one paragraph, 10. Vibe-coding best practices, 11. UI/UX (summary; details in `ui-design-system` skill), 12. Data & domain invariants (summary; details in `shift-domain-rules` skill), 13. Definition of Done, 14. Git conventions, 15. When blocked or unsure, 1. SESSION START (mandatory, in this order) (+8 more)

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
Cohesion: 0.11
Nodes (15): create_equipment(), create_functional_location(), create_job_template(), create_material(), _equipment_snapshot(), _floc_snapshot(), _job_template_snapshot(), _material_snapshot() (+7 more)

### Community 16 - "Role"
Cohesion: 0.11
Nodes (14): RoleForm, Meta, Role, permission_groups(), RoleCreateView, RoleDeleteView, RoleFormContextMixin, RoleListView (+6 more)

### Community 17 - "core/views.py"
Cohesion: 0.25
Nodes (3): health(), home(), ui_catalog()

### Community 19 - "reports.py"
Cohesion: 0.20
Nodes (9): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), _sample_errors(), test_build_error_report_csv_sanitizes_formula_injection(), test_build_error_report_xlsx_sanitizes_formula_injection() (+1 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.16
Nodes (15): make_role(), manager(), viewer(), make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission() (+7 more)

### Community 26 - "View"
Cohesion: 0.05
Nodes (13): MasterImportView, JobAttachmentView, JobCreateView, JobImportTemplateView, JobImportView, JobReactivateView, PendingBacklogView, MyScheduleView (+5 more)

### Community 35 - "Material"
Cohesion: 0.24
Nodes (9): formset_mgmt(), make_role(), manager(), test_create_rejects_non_positive_qty(), test_list_denies_without_permission(), test_list_requires_login(), test_list_shows_counts_and_search(), test_toggle_deactivates_and_audits() (+1 more)

### Community 42 - "audit/views.py"
Cohesion: 0.12
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 53 - "dashboard/services.py"
Cohesion: 0.08
Nodes (13): dashboard_snapshot(), _personnel_by_shift(), publish_dashboard_event(), _readiness_percent(), _redis_client(), _status_counts(), dashboard_partial(), dashboard_stream() (+5 more)

### Community 58 - "test_roster.py"
Cohesion: 0.20
Nodes (7): remove_personnel_from_shift(), _make_personnel(), _make_user(), _seed_shifts(), TestRosterModel, TestRosterServices, TestRosterViews

### Community 60 - "test_roster_excel.py"
Cohesion: 0.21
Nodes (4): generate_roster_template(), _make_user(), _make_workbook_bytes(), TestRosterExcel

### Community 62 - "environment"
Cohesion: 0.05
Nodes (44): context, dockerfile, target, command, condition, environment, healthcheck, image (+36 more)

### Community 72 - "accounts/forms.py"
Cohesion: 0.11
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 73 - "Holly Shift"
Cohesion: 0.20
Nodes (9): Commands, Documentation, Features Implemented, Holly Shift, Key Routes, Layout, Quick start, Stack (+1 more)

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

### Community 85 - "test_dashboard.py"
Cohesion: 0.28
Nodes (10): _job(), _shift(), test_dashboard_summary_api(), test_publish_dashboard_event_noop_without_redis(), test_snapshot_counts_completion_carried_and_readiness(), test_snapshot_empty_scope_completion_none(), test_snapshot_includes_personnel_for_active_shift(), test_supervisor_dashboard_renders() (+2 more)

### Community 86 - "roster/services.py"
Cohesion: 0.15
Nodes (9): export_roster_xlsx(), copy_previous_week(), get_grid_data(), get_my_schedule_data(), get_shift_board_data(), parse_date_param(), today_jakarta(), week_dates() (+1 more)

### Community 92 - "test_master_material.py"
Cohesion: 0.21
Nodes (12): make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 93 - "test_importer_framework.py"
Cohesion: 0.11
Nodes (26): generate_template_workbook(), parse_and_validate_workbook(), _populate_instructions_sheet(), run_atomic_import(), sanitize_excel_cell(), ColumnSpec, TemplateSpec, _make_xlsx() (+18 more)

### Community 94 - "CreateView"
Cohesion: 0.33
Nodes (3): EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView

### Community 95 - "exporters.py"
Cohesion: 0.26
Nodes (11): _export_equipment(), _export_floc(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool(), _write_sheet() (+3 more)

### Community 96 - "master/views.py"
Cohesion: 0.12
Nodes (14): MaterialForm, Meta, ShiftForm, Meta, ToolForm, Meta, EquipmentListView, FunctionalLocationListView (+6 more)

### Community 97 - "User"
Cohesion: 0.15
Nodes (8): Theme, User, create_user(), ensure_super_admin_floor(), _is_active_super_admin(), reset_user_password(), update_user(), _user_snapshot()

### Community 101 - "pytest"
Cohesion: 0.12
Nodes (6): test_referenced_equipment_and_floc_protected_by_job_template(), test_referenced_floc_cannot_be_deleted(), test_referenced_material_and_tool_cannot_be_deleted(), test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 105 - "PermissionRequiredMixin"
Cohesion: 0.09
Nodes (10): PermissionRequiredMixin, _required_codes(), ImportBatchDetailView, ImportBatchListView, JobToolRemoveView, EquipmentToggleActiveView, EquipmentUpdateView, FunctionalLocationUpdateView (+2 more)

### Community 106 - "django_db_models_deletion"
Cohesion: 0.12
Nodes (8): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 107 - "JobTemplateFormMixin"
Cohesion: 0.44
Nodes (3): JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.12
Nodes (16): ImportBatch, Meta, Status, record_import_batch(), ImportResult, _commit_roster_rows(), import_roster_xlsx(), _parse_excel_date() (+8 more)

### Community 109 - "master/models.py"
Cohesion: 0.05
Nodes (31): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+23 more)

### Community 110 - "importer/services.py"
Cohesion: 0.18
Nodes (8): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet(), SheetSpec

### Community 111 - "record"
Cohesion: 0.09
Nodes (8): AuditLogAdmin, Action, AuditLog, Meta, client_ip(), test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.12
Nodes (16): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+8 more)

### Community 113 - "jobs/views.py"
Cohesion: 0.05
Nodes (32): JobMaterialAddForm, JobStatusForm, JobToolAddForm, Attachment, Meta, Job, Meta, Status (+24 more)

### Community 114 - "test_settings.py"
Cohesion: 0.14
Nodes (10): ProfileForm, Meta, manager(), manager_client(), settings_payload(), settings_row(), test_invalid_refresh_interval_is_rejected(), test_photo_limit_uses_setting() (+2 more)

### Community 115 - "Attachment"
Cohesion: 0.12
Nodes (8): JobAssignee, Meta, JobCarryOver, Meta, JobStatusEvent, Meta, JobHandoverNoteView, Session Log (append-only; simpan 20 terakhir, ringkas yang lebih lama)

### Community 116 - "master_importers.py"
Cohesion: 0.20
Nodes (24): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+16 more)

### Community 117 - "Tool"
Cohesion: 0.22
Nodes (5): create_tool(), _tool_snapshot(), update_tool(), ToolCreateView, ToolUpdateView

### Community 118 - "operational_date"
Cohesion: 0.07
Nodes (21): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), _job_slot_snapshot(), reactivate_pending_job() (+13 more)

### Community 120 - "SystemSettingView"
Cohesion: 0.17
Nodes (5): SystemSettingForm, Meta, Command, SystemSettingView, test_load_creates_singleton()

### Community 121 - "JobForm"
Cohesion: 0.32
Nodes (3): JobForm, JobEditView, _warn_off_roster()

### Community 122 - "record"
Cohesion: 0.17
Nodes (6): AuditConfig, record(), log_login(), log_login_failed(), log_logout(), JobMaterialRemoveView

### Community 123 - "test_master_equipment.py"
Cohesion: 0.16
Nodes (16): make_equipment(), make_role(), manager(), test_create_equipment_with_optional_fields_and_audit(), test_create_equipment_without_optional_fields(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+8 more)

### Community 126 - "create_job"
Cohesion: 0.15
Nodes (12): create_job(), find_off_roster_personnel(), generate_job_number(), _make_user(), _seed_shifts_and_masters(), TestCarryOverAndKPIs, TestPendingSearchImportViews, _make_png_bytes() (+4 more)

### Community 127 - "environment"
Cohesion: 0.18
Nodes (11): command, environment, image, restart, volumes, PGTZ, POSTGRES_DB, POSTGRES_INITDB_ARGS (+3 more)

### Community 128 - "scheduler"
Cohesion: 0.22
Nodes (10): condition, db, redis, condition, depends_on, env_file, restart, volumes (+2 more)

### Community 129 - "RosterEntry"
Cohesion: 0.16
Nodes (10): RosterEntry, Meta, ShiftCode, assign_personnel_to_shift(), bulk_fill_roster(), replace_personnel_in_shift(), RosterConflictError, set_roster_cell() (+2 more)

### Community 130 - "services"
Cohesion: 0.25
Nodes (7): name, command, image, restart, volumes, services, redis

### Community 131 - "environment"
Cohesion: 0.48
Nodes (7): DJANGO_SETTINGS_MODULE, POSTGRES_HOST, POSTGRES_PORT, REDIS_URL, TZ, environment, environment

### Community 132 - "accounts/models.py"
Cohesion: 0.14
Nodes (4): UserAdmin, Command, Meta, Permission

### Community 134 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, interval, retries, test, timeout, healthcheck

### Community 135 - "importer/views.py"
Cohesion: 0.15
Nodes (5): export_master_response(), ImportBatchErrorDownloadView, MasterExportView, MasterImportUploadView, MasterTemplateDownloadView

### Community 136 - "roster/views.py"
Cohesion: 0.10
Nodes (13): CopyPreviousWeekForm, RosterCellForm, ShiftAssignForm, ShiftRemoveForm, ShiftReplaceForm, _grid_redirect(), RosterCellUpdateView, RosterCopyPreviousView (+5 more)

### Community 137 - "nginx"
Cohesion: 0.33
Nodes (6): depends_on, image, ports, restart, volumes, nginx

### Community 140 - "volumes"
Cohesion: 0.33
Nodes (6): volumes, backups, media, pgdata, redisdata, static

### Community 143 - "jobs/excel.py"
Cohesion: 0.21
Nodes (8): _commit_job_rows(), generate_job_template(), import_jobs_xlsx(), _parse_date(), _parse_positive_decimal(), _validate_job_rows(), add_job_material(), add_job_tool()

### Community 146 - "create_personnel"
Cohesion: 0.22
Nodes (5): create_personnel(), _snapshot(), update_personnel(), PersonnelCreateView, PersonnelUpdateView

### Community 147 - "build"
Cohesion: 0.60
Nodes (5): context, dockerfile, target, build, build

### Community 148 - "web"
Cohesion: 0.40
Nodes (5): web, env_file, expose, restart, volumes

### Community 149 - "ui.js"
Cohesion: 0.32
Nodes (4): enhanceSelect(), initSearchSelects(), initTooltips(), tooltipLabel()

### Community 150 - "test_ui_revision.py"
Cohesion: 0.38
Nodes (4): test_authenticated_shell_has_clock_sidebar_dropdown_and_logout_modal(), test_job_status_labels_are_english_only(), test_profile_language_anchor_and_signout_uses_modal(), _user()

## Knowledge Gaps
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PermissionRequiredMixin` connect `PermissionRequiredMixin` to `SystemSetting`, `user_views.py`, `importer/views.py`, `roster/views.py`, `test_permissions.py`, `Role`, `create_personnel`, `UserPasswordResetView`, `RosterBulkFillForm`, `set_job_template_active`, `View`, `set_material_active`, `set_functional_location_active`, `set_personnel_active`, `set_tool_active`, `audit/views.py`, `dashboard/services.py`, `CreateView`, `master/views.py`, `User`, `JobTemplateFormMixin`, `jobs/views.py`, `Attachment`, `Tool`, `SystemSettingView`, `JobForm`, `record`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.11333333333333333 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `django_db`, `user_views.py`, `accounts/models.py`, `test_master_shifts.py`, `test_profile.py`, `test_throttle.py`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `import_master_workbook`, `test_audit_ui.py`, `test_roles_ui.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `UserPasswordResetView`, `test_ui_revision.py`, `Material`, `django_urls`, `test_roster.py`, `test_roster_excel.py`, `accounts/forms.py`, `compress_image`, `test_master_personnel.py`, `test_dashboard.py`, `test_master_material.py`, `ImportBatch`, `record`, `jobs/views.py`, `test_settings.py`, `operational_date`, `test_master_equipment.py`, `create_job`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_profile.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1067193675889328 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `SystemSetting`, `RosterEntry`, `jobs/excel.py`, `Role`, `master/services.py`, `create_personnel`, `set_job_template_active`, `set_tool_active`, `set_material_active`, `set_functional_location_active`, `set_personnel_active`, `accounts/forms.py`, `compress_image`, `roster/services.py`, `User`, `PermissionRequiredMixin`, `ImportBatch`, `importer/services.py`, `record`, `jobs/views.py`, `Tool`, `operational_date`, `create_job`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._