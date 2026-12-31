# Graph Report - holly_shift  (2027-01-01)

## Corpus Check
- 185 files · ~197,887 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 8, .woff2 6, .example 2)

## Summary
- 1694 nodes · 3906 edges · 146 communities (77 shown, 69 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 212 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f73720be`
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
- record
- Role
- core/views.py
- test_auth.py
- reports.py
- test_accounts.py
- base.py
- test_master_tool.py
- test_ui_catalog.py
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
- dashboard/views.py
- JobDetailView
- test_roster_excel.py
- ShiftReplaceForm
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
- roster/views.py
- 0002_shift.py
- test_master_material.py
- test_importer_framework.py
- CreateView
- exporters.py
- master/views.py
- User
- django_conf
- test_master_equipment.py
- master/models.py
- JobTemplateFormMixin
- ImportBatch
- master/forms.py
- importer/services.py
- test_audit.py
- PROGRESS.md — Sumber kebenaran progres proyek
- jobs/services.py
- test_settings.py
- dashboard/services.py
- master_importers.py
- Tool
- operational_date
- get_settings
- SystemSettingView
- JobForm
- signals.py
- fixture
- jobs/views.py
- generate_job_template
- test_home_overview.py
- .load
- test_roster_my_schedule.py
- export_master_response
- accounts/models.py
- seed_shifts.py
- JobImportView
- importer/views.py
- RosterBulkFillForm
- pytest
- make_role
- AuditLog

## God Nodes (most connected - your core abstractions)
1. `PermissionRequiredMixin` - 80 edges
2. `record()` - 65 edges
3. `User` - 57 edges
4. `Job` - 44 edges
5. `Shift` - 44 edges
6. `Personnel` - 43 edges
7. `Role` - 41 edges
8. `ImportErrorItem` - 39 edges
9. `RosterEntry` - 38 edges
10. `Material` - 37 edges

## Surprising Connections (you probably didn't know these)
- `Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)` --references--> `SystemSetting`  [INFERRED]
  PROGRESS.md → apps/core/models.py
- `Key Routes` --references--> `SystemSetting`  [INFERRED]
  README.md → apps/core/models.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `ImportBatch`  [INFERRED]
  PROGRESS.md → apps/importer/models.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `record_import_batch()`  [INFERRED]
  PROGRESS.md → apps/importer/services.py
- `Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)` --references--> `_active_plus_current()`  [INFERRED]
  PROGRESS.md → apps/master/forms.py

## Import Cycles
- None detected.

## Communities (146 total, 69 thin omitted)

### Community 0 - "django_db"
Cohesion: 0.15
Nodes (19): Migration, Migration, Migration, make_floc(), test_create_floc_with_parent_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+11 more)

### Community 1 - "SystemSetting"
Cohesion: 0.14
Nodes (7): SystemSetting, DisplayMode, Meta, RetentionAction, Theme, _snapshot(), update_settings()

### Community 2 - "user_views.py"
Cohesion: 0.12
Nodes (11): ResetPasswordForm, UserCreateForm, UserForm, Meta, PermissionRequiredMixin, _required_codes(), reset_user_password(), UserCreateView (+3 more)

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
Nodes (11): import_master_workbook(), MasterImportUploadView, _make_role(), _make_workbook(), test_import_equipment_material_tool_and_template_three_sheets(), test_import_floc_hierarchy_and_cycle_rejection(), test_import_personnel_and_reject_duplicate(), test_import_shift_validates_midnight_and_order() (+3 more)

### Community 13 - "test_audit_ui.py"
Cohesion: 0.20
Nodes (10): make_log(), test_audit_list_requires_login(), test_audit_list_shows_entries(), test_export_neutralises_formulas(), test_filter_by_action(), test_filter_by_username(), test_filter_dates_use_jakarta_time(), test_pagination_splits_entries() (+2 more)

### Community 14 - "test_roles_ui.py"
Cohesion: 0.14
Nodes (3): admin_client(), seeded(), test_role_list_requires_login()

### Community 15 - "record"
Cohesion: 0.09
Nodes (24): record(), create_equipment(), create_functional_location(), create_job_template(), create_material(), create_personnel(), _equipment_snapshot(), _floc_snapshot() (+16 more)

### Community 16 - "Role"
Cohesion: 0.11
Nodes (14): RoleForm, Meta, Role, permission_groups(), RoleCreateView, RoleDeleteView, RoleFormContextMixin, RoleListView (+6 more)

### Community 17 - "core/views.py"
Cohesion: 0.16
Nodes (3): health(), home(), ui_catalog()

### Community 19 - "reports.py"
Cohesion: 0.19
Nodes (10): build_error_report_csv(), build_error_report_xlsx(), error_report_response(), _error_row(), _headers(), ImportBatchErrorDownloadView, _sample_errors(), test_build_error_report_csv_sanitizes_formula_injection() (+2 more)

### Community 20 - "test_accounts.py"
Cohesion: 0.39
Nodes (6): test_create_user_with_username_only(), test_email_is_optional_and_unique_when_present(), test_has_perm_code_uses_role_permissions(), test_multiple_users_may_have_empty_email(), test_superuser_bypasses_permission_codes(), test_user_str_prefers_full_name()

### Community 22 - "test_master_tool.py"
Cohesion: 0.21
Nodes (12): make_role(), make_tool(), manager(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_create_tool_and_audit(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 23 - "test_ui_catalog.py"
Cohesion: 0.47
Nodes (3): test_ui_catalog_has_no_external_assets(), test_ui_catalog_hidden_when_debug_off(), test_ui_catalog_renders_in_debug()

### Community 26 - "View"
Cohesion: 0.05
Nodes (15): _has_perm(), JobAttachmentView, JobMaterialRemoveView, JobMaterialToggleView, JobPlanningView, JobReactivateView, JobToolRemoveView, JobToolToggleView (+7 more)

### Community 35 - "Material"
Cohesion: 0.12
Nodes (16): PersonnelForm, Meta, JobTemplate, Meta, JobTemplateMaterial, Meta, JobTemplateTool, Meta (+8 more)

### Community 42 - "audit/views.py"
Cohesion: 0.12
Nodes (6): audit_csv_response(), safe_cell(), AuditLogExportView, AuditLogListView, filtered_logs(), _parse_date()

### Community 53 - "dashboard/views.py"
Cohesion: 0.15
Nodes (6): _redis_client(), dashboard_partial(), dashboard_stream(), dashboard_summary_api(), _parse_date(), supervisor_dashboard()

### Community 58 - "JobDetailView"
Cohesion: 0.10
Nodes (8): JobMaterialAddForm, JobStatusForm, JobToolAddForm, required_permission_for_transition(), JobDetailView, JobMaterialAddView, JobStatusUpdateView, JobToolAddView

### Community 60 - "test_roster_excel.py"
Cohesion: 0.11
Nodes (8): export_roster_xlsx(), generate_roster_template(), import_roster_xlsx(), RosterImportTemplateView, RosterImportView, _make_user(), _make_workbook_bytes(), TestRosterExcel

### Community 62 - "ShiftReplaceForm"
Cohesion: 0.14
Nodes (7): ShiftAssignForm, ShiftRemoveForm, ShiftReplaceForm, RosterShiftAssignView, RosterShiftRemoveView, RosterShiftReplaceView, _shift_redirect()

### Community 72 - "accounts/forms.py"
Cohesion: 0.13
Nodes (5): EmailOrUsernameAuthenticationForm, StyledPasswordChangeForm, LoginView, LogoutView, PasswordChangeView

### Community 73 - "Holly Shift"
Cohesion: 0.20
Nodes (9): Commands, Documentation, Features Implemented, Holly Shift, Key Routes, Layout, Quick start, Stack (+1 more)

### Community 74 - "Business Requirements Document (BRD)"
Cohesion: 0.04
Nodes (46): 10. Model Data (logis), 11. Kebutuhan Non-Fungsional, 12. Kebutuhan UI/UX, 13. Arsitektur & Tech Stack, 14. Strategi Pengujian, 15. Pengembangan dengan opencode (model gratis) & Efisiensi Token, 16. Integrasi, 17. Timeline (ringkas; detail di `PROGRESS.md`) (+38 more)

### Community 76 - "compress_image"
Cohesion: 0.15
Nodes (9): ProfileView, compress_image(), _encode(), _flatten_to_rgb(), image_bytes(), test_compress_rejects_corrupt_payload(), test_compress_rejects_unsupported_format(), test_compress_resizes_and_returns_jpeg() (+1 more)

### Community 77 - "test_master_personnel.py"
Cohesion: 0.24
Nodes (17): make_personnel(), test_create_personnel(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_filter_by_inactive_status(), test_filter_by_type(), test_list_denies_without_permission(), test_list_requires_login() (+9 more)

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

### Community 86 - "roster/views.py"
Cohesion: 0.08
Nodes (27): get_planning_data(), RosterCellForm, RosterEntry, Meta, ShiftCode, assign_personnel_to_shift(), bulk_fill_roster(), copy_previous_week() (+19 more)

### Community 92 - "test_master_material.py"
Cohesion: 0.21
Nodes (12): make_material(), make_role(), manager(), test_create_material_and_audit(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_and_search(), test_list_denies_without_permission() (+4 more)

### Community 93 - "test_importer_framework.py"
Cohesion: 0.11
Nodes (26): generate_template_workbook(), parse_and_validate_workbook(), _populate_instructions_sheet(), run_atomic_import(), sanitize_excel_cell(), TemplateSpec, _make_xlsx(), test_atomic_import_commits_when_valid() (+18 more)

### Community 94 - "CreateView"
Cohesion: 0.18
Nodes (5): EquipmentCreateView, FunctionalLocationCreateView, MaterialCreateView, PersonnelCreateView, ToolCreateView

### Community 95 - "exporters.py"
Cohesion: 0.41
Nodes (9): _export_equipment(), _export_floc(), _export_material(), _export_personnel(), _export_shift(), _export_template(), _export_tool(), _write_sheet() (+1 more)

### Community 96 - "master/views.py"
Cohesion: 0.06
Nodes (21): ImportBatchListView, EquipmentListView, EquipmentToggleActiveView, EquipmentUpdateView, FunctionalLocationListView, FunctionalLocationToggleActiveView, FunctionalLocationUpdateView, JobTemplateListView (+13 more)

### Community 97 - "User"
Cohesion: 0.14
Nodes (7): Theme, User, create_user(), ensure_super_admin_floor(), _is_active_super_admin(), update_user(), _user_snapshot()

### Community 101 - "django_conf"
Cohesion: 0.18
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 105 - "test_master_equipment.py"
Cohesion: 0.16
Nodes (16): make_equipment(), make_role(), manager(), test_create_equipment_with_optional_fields_and_audit(), test_create_equipment_without_optional_fields(), test_create_rejects_duplicate_code(), test_create_requires_manage_permission(), test_list_denies_without_permission() (+8 more)

### Community 106 - "master/models.py"
Cohesion: 0.08
Nodes (15): _commit_job_rows(), _parse_date(), _parse_positive_decimal(), _validate_job_rows(), Migration, Migration, Equipment, Meta (+7 more)

### Community 107 - "JobTemplateFormMixin"
Cohesion: 0.44
Nodes (3): JobTemplateCreateView, JobTemplateFormMixin, JobTemplateUpdateView

### Community 108 - "ImportBatch"
Cohesion: 0.16
Nodes (12): ImportBatch, Meta, Status, record_import_batch(), ImportResult, import_jobs_xlsx(), importer_user(), make_role() (+4 more)

### Community 109 - "master/forms.py"
Cohesion: 0.10
Nodes (18): _active_plus_current(), EquipmentForm, Meta, FunctionalLocationForm, Meta, JobTemplateForm, Meta, JobTemplateMaterialForm (+10 more)

### Community 110 - "importer/services.py"
Cohesion: 0.12
Nodes (13): _add_error(), _check_file_envelope(), _check_template_version(), _is_empty_row(), _measure_file_bytes(), _normalize_header(), _parse_sheet(), ColumnSpec (+5 more)

### Community 111 - "test_audit.py"
Cohesion: 0.22
Nodes (3): test_record_prefers_forwarded_ip(), test_record_stores_before_after_and_ip(), user()

### Community 112 - "PROGRESS.md — Sumber kebenaran progres proyek"
Cohesion: 0.15
Nodes (12): CURRENT STATE (tulis ulang setiap sesi), Decision Log (ringkas; lengkap di BRD §22), Open Items & Blockers, Phase 0 — Fondasi & Tooling (9–22 Nov 2026), Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026), Phase 3 — Roster (11–31 Jan 2027), Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027), Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027) (+4 more)

### Community 113 - "jobs/services.py"
Cohesion: 0.06
Nodes (35): publish_dashboard_event(), Attachment, Meta, Job, Meta, Status, JobAssignee, Meta (+27 more)

### Community 114 - "test_settings.py"
Cohesion: 0.14
Nodes (10): ProfileForm, Meta, manager(), manager_client(), settings_payload(), settings_row(), test_invalid_refresh_interval_is_rejected(), test_photo_limit_uses_setting() (+2 more)

### Community 115 - "dashboard/services.py"
Cohesion: 0.33
Nodes (4): dashboard_snapshot(), _personnel_by_shift(), _readiness_percent(), _status_counts()

### Community 116 - "master_importers.py"
Cohesion: 0.22
Nodes (23): _check_unique_codes(), _commit_equipment(), _commit_floc(), _commit_job_template(), _commit_material(), _commit_personnel(), _commit_shift(), _commit_tool() (+15 more)

### Community 117 - "Tool"
Cohesion: 0.28
Nodes (5): Tool, Meta, create_tool(), _tool_snapshot(), update_tool()

### Community 118 - "operational_date"
Cohesion: 0.21
Nodes (6): active_shifts(), _load_shifts(), next_shift_slot(), operational_date(), _time_in_shift(), to_jakarta()

### Community 120 - "SystemSettingView"
Cohesion: 0.33
Nodes (3): SystemSettingForm, Meta, SystemSettingView

### Community 121 - "JobForm"
Cohesion: 0.24
Nodes (4): JobForm, JobCreateView, JobEditView, _warn_off_roster()

### Community 122 - "signals.py"
Cohesion: 0.24
Nodes (4): AuditConfig, log_login(), log_login_failed(), log_logout()

### Community 123 - "fixture"
Cohesion: 0.38
Nodes (6): make_role(), manager(), viewer(), make_role(), manager(), viewer()

### Community 126 - "jobs/views.py"
Cohesion: 0.07
Nodes (18): client_ip(), compute_completion_percent(), _job_slot_snapshot(), reactivate_pending_job(), resolve_ending_shift(), run_carry_over(), search_jobs(), update_handover_note() (+10 more)

### Community 127 - "generate_job_template"
Cohesion: 0.20
Nodes (5): export_master_workbook(), generate_job_template(), JobImportTemplateView, test_export_all_remaining_master_keys(), test_export_master_sanitizes_formula_injection()

### Community 128 - "test_home_overview.py"
Cohesion: 0.43
Nodes (5): _job(), _shift(), test_home_aggregates_todays_jobs(), test_home_counts_only_active_personnel(), _user()

### Community 132 - "accounts/models.py"
Cohesion: 0.14
Nodes (4): UserAdmin, Command, Meta, Permission

### Community 135 - "importer/views.py"
Cohesion: 0.15
Nodes (3): ImportBatchDetailView, MasterImportView, MasterTemplateDownloadView

### Community 136 - "RosterBulkFillForm"
Cohesion: 0.20
Nodes (5): CopyPreviousWeekForm, RosterBulkFillForm, _grid_redirect(), RosterBulkFillView, RosterCopyPreviousView

### Community 137 - "pytest"
Cohesion: 0.50
Nodes (3): test_referenced_equipment_and_floc_protected_by_job_template(), test_referenced_floc_cannot_be_deleted(), test_referenced_material_and_tool_cannot_be_deleted()

### Community 140 - "make_role"
Cohesion: 0.67
Nodes (3): make_role(), manager(), viewer()

### Community 143 - "AuditLog"
Cohesion: 0.16
Nodes (4): AuditLogAdmin, Action, AuditLog, Meta

## Knowledge Gaps
- **69 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `test_home_overview.py`, `django_db`, `user_views.py`, `test_roster_my_schedule.py`, `accounts/models.py`, `test_master_shifts.py`, `test_profile.py`, `test_throttle.py`, `test_permissions.py`, `test_users_ui.py`, `test_password.py`, `test_audit_ui.py`, `test_roles_ui.py`, `Role`, `test_auth.py`, `test_accounts.py`, `test_master_tool.py`, `Material`, `test_roster_excel.py`, `accounts/forms.py`, `compress_image`, `test_master_personnel.py`, `test_dashboard.py`, `roster/views.py`, `test_master_material.py`, `test_master_equipment.py`, `master/models.py`, `ImportBatch`, `test_audit.py`, `jobs/services.py`, `test_settings.py`, `jobs/views.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `PermissionRequiredMixin` (e.g. with `RoleCreateView` and `RoleDeleteView`) actually correct?**
  _`PermissionRequiredMixin` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `SystemSetting` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `PermissionRequiredMixin` connect `user_views.py` to `SystemSetting`, `export_master_response`, `JobImportView`, `importer/views.py`, `test_permissions.py`, `RosterBulkFillForm`, `import_master_workbook`, `Role`, `reports.py`, `View`, `audit/views.py`, `JobDetailView`, `test_roster_excel.py`, `ShiftReplaceForm`, `roster/views.py`, `CreateView`, `master/views.py`, `JobTemplateFormMixin`, `SystemSettingView`, `JobForm`, `jobs/views.py`, `generate_job_template`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `User` (e.g. with `UserAdmin` and `UserCreateView`) actually correct?**
  _`User` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `user_views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11724137931034483 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `User`, `user_views.py`, `SystemSetting`, `View`, `accounts/forms.py`, `compress_image`, `ImportBatch`, `importer/services.py`, `AuditLog`, `Role`, `jobs/services.py`, `test_audit.py`, `Tool`, `roster/views.py`, `signals.py`, `jobs/views.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._