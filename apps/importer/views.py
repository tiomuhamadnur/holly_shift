"""Import history and error-report download views (FR-IMP-04, -07)."""
from django.contrib import messages
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views import View
from django.views.generic import DetailView, ListView

from apps.accounts.permissions import PermissionRequiredMixin
from apps.core.datatables import ServerSideDataTableMixin

from .exporters import MASTER_EXPORTERS, export_master_response
from .master_importers import MASTER_IMPORTERS, import_master_workbook
from .models import ImportBatch
from .reports import error_report_response
from .services import generate_template_workbook


class ImportBatchListView(ServerSideDataTableMixin, PermissionRequiredMixin, ListView):
    permission_required = "master.import"
    model = ImportBatch
    template_name = "importer/batch_list.html"
    context_object_name = "batch_list"
    paginate_by = 25
    datatable_order_fields = ("created_at", "template_key", "status", "uploaded_by__username")

    def get_queryset(self):
        queryset = super().get_queryset().select_related("uploaded_by")
        template_key = self.request.GET.get("template", "").strip()
        if template_key:
            queryset = queryset.filter(template_key=template_key)
        status = self.request.GET.get("status", "").strip()
        if status in {ImportBatch.Status.SUCCESS, ImportBatch.Status.FAILED}:
            queryset = queryset.filter(status=status)
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(template_key__icontains=query)
                | Q(filename__icontains=query)
                | Q(uploaded_by__username__icontains=query)
            )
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


class MasterImportView(PermissionRequiredMixin, View):
    permission_required = "master.import"
    template_name = "importer/master_import.html"

    def get(self, request):
        items = [
            {
                "key": key,
                "title": importer.spec.title,
                "version": importer.spec.version,
                "sheets": [s.name for s in importer.spec.sheets],
            }
            for key, importer in MASTER_IMPORTERS.items()
        ]
        return render(request, self.template_name, {"importers": items})


class MasterTemplateDownloadView(PermissionRequiredMixin, View):
    permission_required = "master.import"

    def get(self, request, key):
        importer = MASTER_IMPORTERS.get(key)
        if importer is None:
            raise Http404("Unknown import template")
        stream = generate_template_workbook(importer.spec)
        response = HttpResponse(
            stream.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{key}-template-{importer.spec.version}.xlsx"'
        )
        return response


class MasterImportUploadView(PermissionRequiredMixin, View):
    permission_required = "master.import"

    def post(self, request, key):
        if key not in MASTER_IMPORTERS:
            raise Http404("Unknown import template")
        uploaded = request.FILES.get("file")
        if uploaded is None:
            messages.error(request, _("Please choose an .xlsx file to upload."))
            return redirect("master_import")

        result, batch = import_master_workbook(
            key,
            uploaded,
            filename=uploaded.name,
            actor=request.user,
            request=request,
        )
        if result.ok:
            messages.success(
                request,
                _("Imported %(count)s row(s) successfully.") % {"count": result.total_rows},
            )
        else:
            messages.error(
                request,
                _("Import rejected with %(count)s error(s). Nothing was saved.")
                % {"count": len(result.errors)},
            )
        return redirect("import_batch_detail", pk=batch.pk)


class MasterExportView(PermissionRequiredMixin, View):
    permission_required = "master.view"

    def get(self, request, key):
        if key not in MASTER_EXPORTERS:
            raise Http404("Unknown master export")
        return export_master_response(key)
