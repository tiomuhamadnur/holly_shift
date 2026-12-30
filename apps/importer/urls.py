from django.urls import path

from . import views

urlpatterns = [
    path("master/", views.MasterImportView.as_view(), name="master_import"),
    path(
        "master/<str:key>/template/",
        views.MasterTemplateDownloadView.as_view(),
        name="master_template_download",
    ),
    path(
        "master/<str:key>/upload/",
        views.MasterImportUploadView.as_view(),
        name="master_import_upload",
    ),
    path(
        "master/<str:key>/export/",
        views.MasterExportView.as_view(),
        name="master_export",
    ),
    path("history/", views.ImportBatchListView.as_view(), name="import_batch_list"),
    path(
        "history/<int:pk>/",
        views.ImportBatchDetailView.as_view(),
        name="import_batch_detail",
    ),
    path(
        "history/<int:pk>/errors/",
        views.ImportBatchErrorDownloadView.as_view(),
        name="import_batch_errors_download",
    ),
]
