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
]
