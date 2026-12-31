# Graph Report - holly_shift  (2026-12-31)

## Corpus Check
- 180 files · ~195,634 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 8, .woff2 6, .example 2)

## Summary
- 1635 nodes · 3749 edges · 142 communities (72 shown, 70 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 242 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1e2a31c4`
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
- test_importer_masters.py
- test_audit_ui.py
- test_roles_ui.py
- record
- role_views.py
- test_auth.py
- ImportErrorItem
- test_accounts.py
- base.py
- test_master_tool.py
- test_ui_catalog.py
- permission_codes
- test_health.py
- week_start_for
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
- PermissionRequiredMixin
- docker/entrypoint.sh
- scheduler/entrypoint.sh
- jobs/views.py
- roster/excel.py
- roster/views.py
- roster/services.py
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
- accounts/models.py
- test_roster.py
- 0002_shift.py
- test_master_material.py
- test_importer_framework.py
- CreateView
- exporters.py
- master/views.py
- accounts/services.py
- generate_template_workbook
- django_db
- Equipment
- create_job_template
- ImportBatch
- master/forms.py
- importer/services.py
- record
- PROGRESS.md — Sumber kebenaran progres proyek
- jobs/services.py
- test_settings.py
- jobs/models.py
- master_importers.py
- test_audit.py
- test_jobs_carry_over.py
- get_settings
- SystemSettingView
- RosterConflictError
- signals.py
- fixture
- JobCarryOver
- jobs/excel.py
- specs.py
- seed_settings.py
- Personnel
- get_shift_board_data
- UserAdmin
- search_jobs
- seed_shifts.py
- importer/views.py
- pytest
- JobMaterialRemoveView

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 80 edges
2. `record()` - 65 edges
3. `User` - 55 edges
4. `Job` - 44 edges
5. `Shift` - 41 edges
6. `Personnel` - 41 edges
7. `Role` - 40 edges
8. `ImportErrorItem` - 39 edges
9. `Material` - 37 edges
10. `RosterEntry` - 36 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `Key Routes` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `MasterListMixin`  [INFERRED]
  PROGRESS.md → apps/master/views.py
- `Session Log (append-only; simpan 20 terakhir, ringkas yang lebih lama)` --references--> `MasterListMixin`  [INFERRED]
  PROGRESS.md → apps/master/views.py
- `Features Implemented` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py

## Import Cycles
- None detected.

## Communities (142 total, 70 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.21
Nodes (14): make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission(), test_list_requires_login(), test_list_shows_parent(), test_search_matches_parent_name() (+6 more)

### Community 1 - "SystemSetting"
Cohesion: 0.13
Nodes (7): SystemSetting, DisplayMode, Meta, RetentionAction, Theme, _snapshot(), update_settings()

### Community 2 - "user_views.py"
Cohesion: 0.10
Nodes (12): ResetPasswordForm, UserCreateForm, UserForm, Meta, PermissionRequiredMixin, _required_codes(), reset_user_password(), UserCreateView (+4 more)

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
Cohesion: 0.15
Nodes (9): ProfileForm, Meta, media_root(), test_profile_form_rejects_oversize_file(), test_profile_requires_login(), test_uploaded_photo_is_compressed(), upload(), user() (+1 more)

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

### Community 12 - "test_importer_masters.py"
Cohesion: 0.23
Nodes (13): export_master_workbook(), import_master_workbook(), _make_role(), _make_workbook(), test_export_all_remaining_master_keys(), test_export_master_sanitizes_formula_injection(), test_import_equipment_material_tool_and_template_three_sheets(), test_import_floc_hierarchy_and_cycle_rejection() (+5 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (10): make_log(), test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action(), test_filter_by_username(), test_filter_dates_use_jakarta_time(), test_pagination_splits_entries() (+2 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (3): admin_client(), seeded(), test_role_list_requires_login()

### Community 15 - "record"
Cohesion: 0.09
Nodes (24): record(), create_functional_location(), create_job_template(), create_material(), create_personnel(), create_tool(), _floc_snapshot(), _job_template_snapshot() (+16 more)

### Community 16 - "role_views.py"
Cohesion: 0.08
Nodes (17): RoleForm, Meta, Command, Meta, Permission, Role, permission_groups(), RoleCreateView (+9 more)

### Community 19 - "ImportErrorItem"
Cohesion: 0.22
Nodes (9): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), _sample_errors(), test_build_error_report_csv_sanitizes_formula_injection(), test_build_error_report_xlsx_sanitizes_formula_injection() (+1 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.21
Nodes (12): make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_create_tool_and_audit(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 23 - "test_ui_catalog.py"
Cohesion: 0.47
Nodes (3): test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 26 - "week_start_for"
Cohesion: 0.14
Nodes (8): export_roster_xlsx(), get_grid_data(), get_my_schedule_data(), parse_date_param(), today_jakarta(), week_dates(), week_start_for(), RosterGridView

### Community 35 - "Material"
Cohesion: 0.09
Nodes (21): FunctionalLocation, Meta, JobTemplate, Meta, JobTemplateMaterial, Meta, JobTemplateTool, Meta (+13 more)

### Community 42 - "PermissionRequiredMixin"
Cohesion: 0.13
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 58 - "jobs/views.py"
Cohesion: 0.06
Nodes (18): JobForm, JobMaterialAddForm, JobStatusForm, JobToolAddForm, Attachment, Meta, required_permission_for_transition(), _has_perm() (+10 more)

### Community 60 - "roster/excel.py"
Cohesion: 0.18
Nodes (6): _commit_roster_rows(), generate_roster_template(), _parse_excel_date(), _row_number(), _validate_roster_rows(), RosterImportTemplateView

### Community 62 - "roster/views.py"
Cohesion: 0.09
Nodes (14): CopyPreviousWeekForm, RosterBulkFillForm, ShiftRemoveForm, ShiftReplaceForm, remove_personnel_from_shift(), _grid_redirect(), MyScheduleView, RosterBulkFillView (+6 more)

### Community 72 - "roster/services.py"
Cohesion: 0.29
Nodes (6): assign_personnel_to_shift(), bulk_fill_roster(), replace_personnel_in_shift(), set_roster_cell(), _snapshot(), _validate_shift_code()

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

### Community 85 - "accounts/models.py"
Cohesion: 0.12
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 86 - "test_roster.py"
Cohesion: 0.21
Nodes (7): copy_previous_week(), _make_personnel(), _make_user(), _seed_shifts(), TestRosterModel, TestRosterServices, TestRosterViews

### Community 92 - "test_master_material.py"
Cohesion: 0.21
Nodes (12): make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 93 - "test_importer_framework.py"
Cohesion: 0.20
Nodes (13): _make_xlsx(), test_atomic_import_commits_when_valid(), commit(), test_atomic_import_rejects_all_when_one_row_invalid(), commit(), test_collects_all_row_errors_including_choices_and_required(), test_custom_validate_fn_prevents_commit(), custom_validate() (+5 more)

### Community 94 - "CreateView"
Cohesion: 0.18
Nodes (5): EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView, PersonnelCreateView, ToolCreateView

### Community 95 - "exporters.py"
Cohesion: 0.30
Nodes (11): _export_equipment(), _export_floc(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool(), _write_sheet() (+3 more)

### Community 96 - "master/views.py"
Cohesion: 0.07
Nodes (20): EquipmentListView, EquipmentToggleActiveView, EquipmentUpdateView, FunctionalLocationListView, FunctionalLocationToggleActiveView, FunctionalLocationUpdateView, JobTemplateListView, JobTemplateToggleActiveView (+12 more)

### Community 97 - "accounts/services.py"
Cohesion: 0.14
Nodes (7): Theme, User, create_user(), ensure_super_admin_floor(), _is_active_super_admin(), update_user(), _user_snapshot()

### Community 101 - "generate_template_workbook"
Cohesion: 0.22
Nodes (5): generate_template_workbook(), _populate_instructions_sheet(), generate_job_template(), JobImportTemplateView, test_generate_template_includes_instructions_version_and_dropdown()

### Community 105 - "django_db"
Cohesion: 0.11
Nodes (21): Migration, Migration, Migration, Migration, Migration, Migration, make_equipment(), test_create_equipment_with_optional_fields_and_audit() (+13 more)

### Community 106 - "Equipment"
Cohesion: 0.24
Nodes (5): Equipment, Meta, create_equipment(), _equipment_snapshot(), update_equipment()

### Community 107 - "create_job_template"
Cohesion: 0.44
Nodes (3): JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.08
Nodes (18): ImportBatch, Meta, Status, record_import_batch(), ImportResult, import_jobs_xlsx(), JobImportView, import_roster_xlsx() (+10 more)

### Community 109 - "master/forms.py"
Cohesion: 0.09
Nodes (20): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+12 more)

### Community 110 - "importer/services.py"
Cohesion: 0.13
Nodes (16): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), parse_and_validate_workbook(), _parse_sheet() (+8 more)

### Community 111 - "record"
Cohesion: 0.13
Nodes (5): AuditLogAdmin, Action, AuditLog, Meta, client_ip()

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.17
Nodes (11): Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027), Phase 6 — Hardening, Deploy, UAT, Go-Live (8–31 Mar 2027) (+3 more)

### Community 113 - "jobs/services.py"
Cohesion: 0.11
Nodes (21): Job, Meta, Status, _actor_or_none(), compute_readiness_percent(), create_job(), find_off_roster_personnel(), generate_job_number() (+13 more)

### Community 114 - "test_settings.py"
Cohesion: 0.15
Nodes (8): manager(), manager_client(), settings_payload(), settings_row(), test_invalid_refresh_interval_is_rejected(), test_load_creates_singleton(), test_settings_view_requires_login(), test_update_settings_writes_audit()

### Community 115 - "jobs/models.py"
Cohesion: 0.09
Nodes (12): JobAssignee, Meta, JobMaterial, Meta, JobStatusEvent, Meta, JobTool, Meta (+4 more)

### Community 116 - "master_importers.py"
Cohesion: 0.21
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "test_audit.py"
Cohesion: 0.22
Nodes (3): test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 118 - "test_jobs_carry_over.py"
Cohesion: 0.07
Nodes (18): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), home(), compute_completion_percent() (+10 more)

### Community 119 - "get_settings"
Cohesion: 0.12
Nodes (5): ForcePasswordChangeMiddleware, UserLanguageMiddleware, IdleTimeoutMiddleware, get_settings(), test_user_language_middleware_activates_saved_language()

### Community 120 - "SystemSettingView"
Cohesion: 0.33
Nodes (3): SystemSettingForm, Meta, SystemSettingView

### Community 121 - "RosterConflictError"
Cohesion: 0.25
Nodes (3): RosterConflictError, RosterCellUpdateView, _wants_json()

### Community 122 - "signals.py"
Cohesion: 0.24
Nodes (4): AuditConfig, log_login(), log_login_failed(), log_logout()

### Community 123 - "fixture"
Cohesion: 0.38
Nodes (6): make_role(), manager(), viewer(), make_role(), manager(), viewer()

### Community 126 - "JobCarryOver"
Cohesion: 0.17
Nodes (8): update_handover_note(), JobCarryOver, Meta, JobHandoverNoteView, _make_user(), _seed_shifts_and_masters(), TestCarryOverAndKPIs, TestPendingSearchImportViews

### Community 127 - "jobs/excel.py"
Cohesion: 0.12
Nodes (10): Migration, _commit_job_rows(), _parse_date(), _parse_positive_decimal(), _validate_job_rows(), Migration, add_job_material(), add_job_tool() (+2 more)

### Community 130 - "Personnel"
Cohesion: 0.10
Nodes (9): Personnel, Meta, Type, RosterCellForm, ShiftAssignForm, RosterEntry, Meta, ShiftCode (+1 more)

### Community 135 - "importer/views.py"
Cohesion: 0.06
Nodes (10): health(), ui_catalog(), export_master_response(), ImportBatchDetailView, ImportBatchErrorDownloadView, ImportBatchListView, MasterExportView, MasterImportUploadView (+2 more)

### Community 136 - "pytest"
Cohesion: 0.50
Nodes (3): test_referenced_equipment_and_floc_protected_by_job_template(), test_referenced_floc_cannot_be_deleted(), test_referenced_material_and_tool_cannot_be_deleted()

## Knowledge Gaps
- **70 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PermissionRequiredMixin` connect `user_views.py` to `SystemSetting`, `get_shift_board_data`, `search_jobs`, `importer/views.py`, `test_permissions.py`, `JobMaterialRemoveView`, `role_views.py`, `week_start_for`, `PermissionRequiredMixin`, `jobs/views.py`, `roster/excel.py`, `roster/views.py`, `CreateView`, `master/views.py`, `generate_template_workbook`, `create_job_template`, `ImportBatch`, `jobs/models.py`, `test_jobs_carry_over.py`, `SystemSettingView`, `RosterConflictError`, `JobCarryOver`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._
- **Why does `User` connect `accounts/services.py` to `django_db`, `user_views.py`, `Personnel`, `UserAdmin`, `test_master_shifts.py`, `test_profile.py`, `test_throttle.py`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `test_importer_masters.py`, `test_audit_ui.py`, `test_roles_ui.py`, `role_views.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `Material`, `compress_image`, `test_master_personnel.py`, `accounts/models.py`, `test_roster.py`, `test_master_material.py`, `django_db`, `ImportBatch`, `jobs/services.py`, `test_settings.py`, `test_audit.py`, `test_jobs_carry_over.py`, `JobCarryOver`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `user_views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10227272727272728 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `SystemSetting`, `user_views.py`, `JobMaterialRemoveView`, `role_views.py`, `jobs/views.py`, `roster/services.py`, `compress_image`, `accounts/models.py`, `test_roster.py`, `accounts/services.py`, `Equipment`, `ImportBatch`, `importer/services.py`, `record`, `jobs/services.py`, `test_audit.py`, `test_jobs_carry_over.py`, `signals.py`, `JobCarryOver`, `jobs/excel.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._