# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 181 files · ~196,046 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 8, .woff2 6, .example 2)

## Summary
- 1643 nodes · 3774 edges · 150 communities (76 shown, 74 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 239 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `75848a58`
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
- master/services.py
- PermissionRequiredMixin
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
- create_job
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
- master/forms.py
- test_roster.py
- 0002_shift.py
- test_master_material.py
- test_importer_framework.py
- CreateView
- exporters.py
- master/views.py
- accounts/services.py
- django_conf
- test_master_equipment.py
- master/models.py
- create_job_template
- ImportBatch
- master/forms.py
- importer/services.py
- record
- PROGRESS.md — Sumber kebenaran progres proyek
- jobs/services.py
- test_settings.py
- reactivate_pending_job
- master_importers.py
- JobTemplate
- test_jobs_carry_over.py
- get_settings
- SystemSettingView
- JobForm
- AuditConfig
- fixture
- JobCarryOver
- jobs/excel.py
- Personnel
- seed_settings.py
- Personnel
- create_material
- Role
- UpdateView
- create_functional_location
- importer/views.py
- RosterBulkFillForm
- JobMaterial
- ShiftReplaceForm
- AuditLogAdmin
- FunctionalLocation
- JobTemplateTool
- set_job_template_active
- set_tool_active
- set_material_active
- set_functional_location_active

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 80 edges
2. `record()` - 65 edges
3. `User` - 56 edges
4. `Job` - 45 edges
5. `Shift` - 42 edges
6. `Personnel` - 42 edges
7. `Role` - 40 edges
8. `ImportErrorItem` - 39 edges
9. `Material` - 37 edges
10. `RosterEntry` - 36 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `Key Routes` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `_active_plus_current()`  [INFERRED]
  PROGRESS.md → apps/master/forms.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `PersonnelForm`  [INFERRED]
  PROGRESS.md → apps/master/forms.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `Equipment`  [INFERRED]
  PROGRESS.md → apps/master/models.py

## Import Cycles
- None detected.

## Communities (150 total, 74 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.17
Nodes (17): Migration, Migration, Migration, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+9 more)

### Community 1 - "SystemSetting"
Cohesion: 0.13
Nodes (7): SystemSetting, DisplayMode, Meta, RetentionAction, Theme, _snapshot(), update_settings()

### Community 2 - "user_views.py"
Cohesion: 0.11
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
Cohesion: 0.15
Nodes (9): ProfileForm, Meta, media_root(), test_profile_form_rejects_oversize_file(), test_profile_requires_login(), test_uploaded_photo_is_compressed(), upload(), user() (+1 more)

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

### Community 12 - "test_importer_masters.py"
Cohesion: 0.18
Nodes (14): export_master_workbook(), import_master_workbook(), MasterImportUploadView, _make_role(), _make_workbook(), test_export_all_remaining_master_keys(), test_export_master_sanitizes_formula_injection(), test_import_equipment_material_tool_and_template_three_sheets() (+6 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (10): make_log(), test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action(), test_filter_by_username(), test_filter_dates_use_jakarta_time(), test_pagination_splits_entries() (+2 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (3): admin_client(), seeded(), test_role_list_requires_login()

### Community 15 - "master/services.py"
Cohesion: 0.18
Nodes (8): create_equipment(), create_tool(), _equipment_snapshot(), _shift_snapshot(), _tool_snapshot(), update_equipment(), update_shift(), update_tool()

### Community 16 - "PermissionRequiredMixin"
Cohesion: 0.11
Nodes (11): RoleForm, Meta, PermissionRequiredMixin, _required_codes(), permission_groups(), RoleCreateView, RoleDeleteView, RoleFormContextMixin (+3 more)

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
Cohesion: 0.15
Nodes (10): bulk_fill_roster(), copy_previous_week(), get_grid_data(), get_my_schedule_data(), get_shift_board_data(), parse_date_param(), _snapshot(), today_jakarta() (+2 more)

### Community 35 - "Material"
Cohesion: 0.14
Nodes (15): JobTemplateMaterial, Meta, Material, Meta, commit(), formset_mgmt(), make_role(), manager() (+7 more)

### Community 42 - "PermissionRequiredMixin"
Cohesion: 0.13
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 58 - "jobs/views.py"
Cohesion: 0.09
Nodes (12): JobMaterialAddForm, JobStatusForm, JobToolAddForm, get_planning_data(), required_permission_for_transition(), _has_perm(), JobDetailView, JobMaterialAddView (+4 more)

### Community 60 - "roster/excel.py"
Cohesion: 0.14
Nodes (10): _commit_roster_rows(), export_roster_xlsx(), generate_roster_template(), import_roster_xlsx(), _parse_excel_date(), _row_number(), _validate_roster_rows(), _make_user() (+2 more)

### Community 62 - "roster/views.py"
Cohesion: 0.08
Nodes (16): CopyPreviousWeekForm, ShiftAssignForm, ShiftRemoveForm, _grid_redirect(), MyScheduleView, RosterCellUpdateView, RosterCopyPreviousView, RosterExportView (+8 more)

### Community 72 - "create_job"
Cohesion: 0.23
Nodes (8): create_job(), find_off_roster_personnel(), generate_job_number(), _make_png_bytes(), _make_user(), _seed_basics(), TestJobServices, TestJobViewsAndPermissions

### Community 73 - "Holly Shift"
Cohesion: 0.20
Nodes (9): Commands, Documentation, Features Implemented, Holly Shift, Key Routes, Layout, Quick start, Stack (+1 more)

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 76 - "compress_image"
Cohesion: 0.08
Nodes (14): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView, ProfileView, compress_image(), _encode() (+6 more)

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

### Community 85 - "master/forms.py"
Cohesion: 0.15
Nodes (8): MaterialForm, Meta, PersonnelForm, Meta, ShiftForm, Meta, ToolForm, Meta

### Community 86 - "test_roster.py"
Cohesion: 0.14
Nodes (11): assign_personnel_to_shift(), remove_personnel_from_shift(), replace_personnel_in_shift(), set_roster_cell(), _validate_shift_code(), _make_personnel(), _make_user(), _seed_shifts() (+3 more)

### Community 92 - "test_master_material.py"
Cohesion: 0.21
Nodes (12): make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 93 - "test_importer_framework.py"
Cohesion: 0.12
Nodes (25): generate_template_workbook(), parse_and_validate_workbook(), _populate_instructions_sheet(), run_atomic_import(), sanitize_excel_cell(), TemplateSpec, _make_xlsx(), test_atomic_import_commits_when_valid() (+17 more)

### Community 94 - "CreateView"
Cohesion: 0.22
Nodes (4): EquipmentCreateView, FunctionalLocationCreateView, PersonnelCreateView, ToolCreateView

### Community 95 - "exporters.py"
Cohesion: 0.41
Nodes (9): _export_equipment(), _export_floc(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool(), _write_sheet() (+1 more)

### Community 96 - "master/views.py"
Cohesion: 0.12
Nodes (12): set_equipment_active(), set_personnel_active(), EquipmentListView, EquipmentToggleActiveView, FunctionalLocationListView, JobTemplateListView, MasterListMixin, MaterialListView (+4 more)

### Community 97 - "accounts/services.py"
Cohesion: 0.10
Nodes (13): Theme, User, create_role(), create_user(), delete_role(), ensure_super_admin_floor(), _is_active_super_admin(), reset_user_password() (+5 more)

### Community 101 - "django_conf"
Cohesion: 0.18
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 105 - "test_master_equipment.py"
Cohesion: 0.16
Nodes (16): make_equipment(), make_role(), manager(), test_create_equipment_with_optional_fields_and_audit(), test_create_equipment_without_optional_fields(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+8 more)

### Community 106 - "master/models.py"
Cohesion: 0.13
Nodes (6): Migration, Migration, Equipment, Meta, Tool, Meta

### Community 107 - "create_job_template"
Cohesion: 0.24
Nodes (6): create_job_template(), _job_template_snapshot(), update_job_template(), JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.20
Nodes (9): ImportBatch, Meta, Status, record_import_batch(), ImportResult, Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027), test_history_views_require_master_import_permission(), test_record_import_batch_failure_persists_errors() (+1 more)

### Community 109 - "master/forms.py"
Cohesion: 0.13
Nodes (15): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+7 more)

### Community 110 - "importer/services.py"
Cohesion: 0.12
Nodes (9): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet(), ColumnSpec (+1 more)

### Community 111 - "record"
Cohesion: 0.10
Nodes (11): Action, AuditLog, Meta, client_ip(), record(), log_login(), log_login_failed(), log_logout() (+3 more)

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.15
Nodes (12): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+4 more)

### Community 113 - "jobs/services.py"
Cohesion: 0.13
Nodes (14): Job, Meta, Status, _actor_or_none(), add_job_material(), add_job_tool(), compute_readiness_percent(), JobConflictError (+6 more)

### Community 114 - "test_settings.py"
Cohesion: 0.15
Nodes (8): manager(), manager_client(), settings_payload(), settings_row(), test_invalid_refresh_interval_is_rejected(), test_load_creates_singleton(), test_settings_view_requires_login(), test_update_settings_writes_audit()

### Community 115 - "reactivate_pending_job"
Cohesion: 0.10
Nodes (10): reactivate_pending_job(), Attachment, Meta, JobAssignee, Meta, JobStatusEvent, Meta, JobAttachmentView (+2 more)

### Community 116 - "master_importers.py"
Cohesion: 0.21
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "JobTemplate"
Cohesion: 0.17
Nodes (6): JobTool, Meta, _copy_template_checklists(), JobToolToggleView, JobTemplate, Meta

### Community 118 - "test_jobs_carry_over.py"
Cohesion: 0.05
Nodes (24): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta(), health(), home() (+16 more)

### Community 119 - "get_settings"
Cohesion: 0.12
Nodes (5): ForcePasswordChangeMiddleware, UserLanguageMiddleware, IdleTimeoutMiddleware, get_settings(), test_user_language_middleware_activates_saved_language()

### Community 120 - "SystemSettingView"
Cohesion: 0.33
Nodes (3): SystemSettingForm, Meta, SystemSettingView

### Community 121 - "JobForm"
Cohesion: 0.24
Nodes (4): JobForm, JobCreateView, JobEditView, _warn_off_roster()

### Community 123 - "fixture"
Cohesion: 0.38
Nodes (6): importer_user(), make_role(), viewer_user(), make_role(), manager(), viewer()

### Community 126 - "JobCarryOver"
Cohesion: 0.11
Nodes (11): compute_completion_percent(), search_jobs(), update_handover_note(), JobCarryOver, Meta, JobHandoverNoteView, JobSearchView, _make_user() (+3 more)

### Community 127 - "jobs/excel.py"
Cohesion: 0.15
Nodes (8): _commit_job_rows(), generate_job_template(), import_jobs_xlsx(), _parse_date(), _parse_positive_decimal(), _validate_job_rows(), JobImportTemplateView, JobImportView

### Community 128 - "Personnel"
Cohesion: 0.24
Nodes (6): Personnel, Meta, Type, create_personnel(), _snapshot(), update_personnel()

### Community 130 - "Personnel"
Cohesion: 0.12
Nodes (6): RosterCellForm, RosterEntry, Meta, ShiftCode, RosterConflictError, test_my_schedule_shows_personnel_shifts_and_hours()

### Community 131 - "create_material"
Cohesion: 0.22
Nodes (5): create_material(), _material_snapshot(), update_material(), MaterialCreateView, MaterialUpdateView

### Community 132 - "Role"
Cohesion: 0.14
Nodes (5): UserAdmin, Command, Meta, Permission, Role

### Community 133 - "UpdateView"
Cohesion: 0.22
Nodes (4): EquipmentUpdateView, PersonnelUpdateView, ShiftUpdateView, ToolUpdateView

### Community 134 - "create_functional_location"
Cohesion: 0.29
Nodes (4): create_functional_location(), _floc_snapshot(), update_functional_location(), FunctionalLocationUpdateView

### Community 135 - "importer/views.py"
Cohesion: 0.12
Nodes (5): ImportBatchDetailView, ImportBatchErrorDownloadView, ImportBatchListView, MasterImportView, MasterTemplateDownloadView

### Community 137 - "JobMaterial"
Cohesion: 0.20
Nodes (4): JobMaterial, Meta, JobMaterialRemoveView, JobMaterialToggleView

## Knowledge Gaps
- **74 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `accounts/services.py` to `django_db`, `user_views.py`, `Personnel`, `Role`, `test_master_shifts.py`, `test_profile.py`, `test_throttle.py`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `test_importer_masters.py`, `test_audit_ui.py`, `test_roles_ui.py`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `week_start_for`, `Material`, `roster/excel.py`, `create_job`, `compress_image`, `test_master_personnel.py`, `test_roster.py`, `test_master_material.py`, `test_master_equipment.py`, `master/models.py`, `ImportBatch`, `record`, `jobs/services.py`, `test_settings.py`, `test_jobs_carry_over.py`, `JobCarryOver`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._
- **Why does `PermissionRequiredMixin` connect `PermissionRequiredMixin` to `SystemSetting`, `user_views.py`, `create_material`, `UpdateView`, `create_functional_location`, `importer/views.py`, `RosterBulkFillForm`, `JobMaterial`, `test_permissions.py`, `test_importer_masters.py`, `ShiftReplaceForm`, `set_job_template_active`, `set_tool_active`, `set_material_active`, `set_functional_location_active`, `PermissionRequiredMixin`, `jobs/views.py`, `roster/views.py`, `CreateView`, `master/views.py`, `create_job_template`, `reactivate_pending_job`, `JobTemplate`, `test_jobs_carry_over.py`, `SystemSettingView`, `JobForm`, `JobCarryOver`, `jobs/excel.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `user_views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1103448275862069 - nodes in this community are weakly interconnected._
- **Why does `AuditLog` connect `record` to `django_db`, `SystemSetting`, `test_master_shifts.py`, `test_profile.py`, `test_users_ui.py`, `test_audit_ui.py`, `test_roles_ui.py`, `AuditLogAdmin`, `master/services.py`, `test_master_tool.py`, `week_start_for`, `Material`, `PermissionRequiredMixin`, `roster/excel.py`, `compress_image`, `test_master_personnel.py`, `test_master_material.py`, `accounts/services.py`, `test_master_equipment.py`, `master/models.py`, `ImportBatch`, `importer/services.py`, `jobs/services.py`, `test_settings.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._