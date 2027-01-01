from django.urls import path

from . import views

urlpatterns = [
    path("", views.RosterGridView.as_view(), name="roster_grid"),
    path("calendar/", views.RosterCalendarView.as_view(), name="roster_calendar"),
    path("cell/", views.RosterCellUpdateView.as_view(), name="roster_cell_update"),
    path("bulk/", views.RosterBulkFillView.as_view(), name="roster_bulk_fill"),
    path("team-assign/", views.RosterTeamAssignView.as_view(), name="roster_team_assign"),
    path("copy-previous/", views.RosterCopyPreviousView.as_view(), name="roster_copy_previous"),
    path("shifts/", views.RosterShiftView.as_view(), name="roster_shift_view"),
    path("shifts/assign/", views.RosterShiftAssignView.as_view(), name="roster_shift_assign"),
    path("shifts/remove/", views.RosterShiftRemoveView.as_view(), name="roster_shift_remove"),
    path("shifts/replace/", views.RosterShiftReplaceView.as_view(), name="roster_shift_replace"),
    path("import/", views.RosterImportView.as_view(), name="roster_import"),
    path(
        "import/template/",
        views.RosterImportTemplateView.as_view(),
        name="roster_import_template",
    ),
    path("export/", views.RosterExportView.as_view(), name="roster_export"),
    path("my/", views.MyScheduleView.as_view(), name="roster_my_schedule"),
]
