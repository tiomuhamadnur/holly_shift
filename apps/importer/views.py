"""Import history and error-report download views (FR-IMP-04, -07)."""
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.generic import DetailView, ListView

from apps.accounts.permissions import PermissionRequiredMixin

from .models import ImportBatch
from .reports import error_report_response


class ImportBatchListView(PermissionRequiredMixin, ListView):
    permission_required = "master.import"
    model = ImportBatch
    template_name = "importer/batch_list.html"
    context_object_name = "batch_list"
    paginate_by = 25

    def get_queryset(self):
        queryset = super().get_queryset().select_related("uploaded_by")
        template_key = self.request.GET.get("template", "").strip()
        if template_key:
            queryset = queryset.filter(template_key=template_key)
        status = self.request.GET.get("status", "").strip()
        if status in {ImportBatch.Status.SUCCESS, ImportBatch.Status.FAILED}:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["template_filter"] = self.request.GET.get("template", "").strip()
        context["status_filter"] = self.request.GET.get("status", "").strip()
        context["status_choices"] = ImportBatch.Status.choices
        return context


class ImportBatchDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "master.import"
    model = ImportBatch
    template_name = "importer/batch_detail.html"
    context_object_name = "batch"

    def get_queryset(self):
        return super().get_queryset().select_related("uploaded_by")


class ImportBatchErrorDownloadView(PermissionRequiredMixin, View):
    permission_required = "master.import"

    def get(self, request, pk):
        batch = get_object_or_404(ImportBatch, pk=pk)
        fmt = request.GET.get("format", "xlsx")
        stem = f"import-errors-{batch.pk}"
        return error_report_response(batch.error_items(), fmt=fmt, filename_stem=stem)
