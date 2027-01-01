"""Root URL configuration."""
from django.contrib import admin
from django.urls import include, path

from apps.dashboard import views as dashboard_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("audit/", include("apps.audit.urls")),
    path("master/", include("apps.master.urls")),
    path("roster/", include("apps.roster.urls")),
    path("jobs/", include("apps.jobs.urls")),
    path("import/", include("apps.importer.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("display/", dashboard_views.room_display, name="public_display"),
    path("api/public/summary/", dashboard_views.public_summary_api, name="public_summary_api"),
    path("", include("apps.core.urls")),
]
