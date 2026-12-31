"""Root URL configuration."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("audit/", include("apps.audit.urls")),
    path("master/", include("apps.master.urls")),
    path("roster/", include("apps.roster.urls")),
    path("jobs/", include("apps.jobs.urls")),
    path("import/", include("apps.importer.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("", include("apps.core.urls")),
]
