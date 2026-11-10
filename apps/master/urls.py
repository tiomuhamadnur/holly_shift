from django.urls import path

from . import views

urlpatterns = [
    path("personnel/", views.PersonnelListView.as_view(), name="personnel_list"),
    path(
        "personnel/<int:pk>/toggle-active/",
        views.PersonnelToggleActiveView.as_view(),
        name="personnel_toggle_active",
    ),
]
