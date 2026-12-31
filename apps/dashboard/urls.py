"""URL routes for dashboard (FR-DB-01..06)."""
from django.urls import path

from . import views

urlpatterns = [
    path("supervisor/", views.supervisor_dashboard, name="dashboard_supervisor"),
    path("supervisor/partial/", views.dashboard_partial, name="dashboard_partial"),
    path("supervisor/stream/", views.dashboard_stream, name="dashboard_stream"),
    path("api/summary/", views.dashboard_summary_api, name="dashboard_summary_api"),
]
