from django.urls import path

from . import views

urlpatterns = [
    path("personnel/", views.PersonnelListView.as_view(), name="personnel_list"),
    path("personnel/new/", views.PersonnelCreateView.as_view(), name="personnel_create"),
    path(
        "personnel/<int:pk>/edit/",
        views.PersonnelUpdateView.as_view(),
        name="personnel_update",
    ),
    path(
        "personnel/<int:pk>/toggle-active/",
        views.PersonnelToggleActiveView.as_view(),
        name="personnel_toggle_active",
    ),
    path("teams/", views.TeamListView.as_view(), name="team_list"),
    path("teams/new/", views.TeamCreateView.as_view(), name="team_create"),
    path("teams/<int:pk>/edit/", views.TeamUpdateView.as_view(), name="team_update"),
    path(
        "teams/<int:pk>/toggle-active/",
        views.TeamToggleActiveView.as_view(),
        name="team_toggle_active",
    ),
    path("shifts/", views.ShiftListView.as_view(), name="shift_list"),
    path(
        "shifts/<int:pk>/edit/",
        views.ShiftUpdateView.as_view(),
        name="shift_update",
    ),
    path("functional-locations/", views.FunctionalLocationListView.as_view(), name="floc_list"),
    path(
        "functional-locations/new/",
        views.FunctionalLocationCreateView.as_view(),
        name="floc_create",
    ),
    path(
        "functional-locations/<int:pk>/edit/",
        views.FunctionalLocationUpdateView.as_view(),
        name="floc_update",
    ),
    path(
        "functional-locations/<int:pk>/toggle-active/",
        views.FunctionalLocationToggleActiveView.as_view(),
        name="floc_toggle_active",
    ),
    path("equipment/", views.EquipmentListView.as_view(), name="equipment_list"),
    path("equipment/new/", views.EquipmentCreateView.as_view(), name="equipment_create"),
    path(
        "equipment/<int:pk>/edit/",
        views.EquipmentUpdateView.as_view(),
        name="equipment_update",
    ),
    path(
        "equipment/<int:pk>/toggle-active/",
        views.EquipmentToggleActiveView.as_view(),
        name="equipment_toggle_active",
    ),
    path("materials/", views.MaterialListView.as_view(), name="material_list"),
    path("materials/new/", views.MaterialCreateView.as_view(), name="material_create"),
    path(
        "materials/<int:pk>/edit/",
        views.MaterialUpdateView.as_view(),
        name="material_update",
    ),
    path(
        "materials/<int:pk>/toggle-active/",
        views.MaterialToggleActiveView.as_view(),
        name="material_toggle_active",
    ),
    path("tools/", views.ToolListView.as_view(), name="tool_list"),
    path("tools/new/", views.ToolCreateView.as_view(), name="tool_create"),
    path(
        "tools/<int:pk>/edit/",
        views.ToolUpdateView.as_view(),
        name="tool_update",
    ),
    path(
        "tools/<int:pk>/toggle-active/",
        views.ToolToggleActiveView.as_view(),
        name="tool_toggle_active",
    ),
    path("job-templates/", views.JobTemplateListView.as_view(), name="job_template_list"),
    path(
        "job-templates/new/",
        views.JobTemplateCreateView.as_view(),
        name="job_template_create",
    ),
    path(
        "job-templates/<int:pk>/edit/",
        views.JobTemplateUpdateView.as_view(),
        name="job_template_update",
    ),
    path(
        "job-templates/<int:pk>/toggle-active/",
        views.JobTemplateToggleActiveView.as_view(),
        name="job_template_toggle_active",
    ),
]
