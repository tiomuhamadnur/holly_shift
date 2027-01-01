from django.urls import path

from . import views

urlpatterns = [
    path("", views.JobPlanningView.as_view(), name="job_list"),
    path("pending/", views.PendingBacklogView.as_view(), name="job_pending_backlog"),
    path("search/", views.JobSearchView.as_view(), name="job_search"),
    path("import/", views.JobImportView.as_view(), name="job_import"),
    path("import/template/", views.JobImportTemplateView.as_view(), name="job_import_template"),
    path("new/", views.JobCreateView.as_view(), name="job_create"),
    path("roster-preview/", views.JobRosterPreviewView.as_view(), name="job_roster_preview"),
    path("<int:pk>/", views.JobDetailView.as_view(), name="job_detail"),
    path("<int:pk>/edit/", views.JobEditView.as_view(), name="job_edit"),
    path("<int:pk>/status/", views.JobStatusUpdateView.as_view(), name="job_status_update"),
    path("<int:pk>/reactivate/", views.JobReactivateView.as_view(), name="job_reactivate"),
    path(
        "<int:pk>/carry-over/<int:carry_id>/note/",
        views.JobHandoverNoteView.as_view(),
        name="job_handover_note",
    ),
    path(
        "<int:pk>/checklist/material/add/",
        views.JobMaterialAddView.as_view(),
        name="job_material_add",
    ),
    path(
        "<int:pk>/checklist/material/<int:item_id>/toggle/",
        views.JobMaterialToggleView.as_view(),
        name="job_material_toggle",
    ),
    path(
        "<int:pk>/checklist/material/<int:item_id>/remove/",
        views.JobMaterialRemoveView.as_view(),
        name="job_material_remove",
    ),
    path(
        "<int:pk>/checklist/tool/add/",
        views.JobToolAddView.as_view(),
        name="job_tool_add",
    ),
    path(
        "<int:pk>/checklist/tool/<int:item_id>/toggle/",
        views.JobToolToggleView.as_view(),
        name="job_tool_toggle",
    ),
    path(
        "<int:pk>/checklist/tool/<int:item_id>/remove/",
        views.JobToolRemoveView.as_view(),
        name="job_tool_remove",
    ),
    path("attachments/<int:pk>/", views.JobAttachmentView.as_view(), name="job_attachment_view"),
]
