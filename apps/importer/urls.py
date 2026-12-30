from django.urls import path

from . import views

urlpatterns = [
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
