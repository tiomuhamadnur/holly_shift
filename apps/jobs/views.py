"""Thin job views: authorize, call services, render (FR-JOB-01..08, BR-14)."""
import base64

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views import View

from apps.accounts.permissions import PermissionRequiredMixin
from apps.audit.services import record
from apps.master.models import JobTemplate
from apps.roster.services import parse_date_param, today_jakarta

from .forms import JobForm, JobMaterialAddForm, JobStatusForm, JobToolAddForm
from .models import Attachment, Job, JobMaterial, JobTool
from .services import (
    ALLOWED_TRANSITIONS,
    JobConflictError,
    add_job_material,
    add_job_tool,
    compute_readiness_percent,
    create_job,
    get_planning_data,
    required_permission_for_transition,
    toggle_material_ready,
    toggle_tool_ready,
    transition_job_status,
    update_job,
)


def _warn_off_roster(request, off_roster) -> None:
    if off_roster:
        names = ", ".join(p.name for p in off_roster)
        messages.warning(
            request,
            _("Heads up: %(names)s not rostered on this shift.") % {"names": names},
        )


def _has_perm(user, code: str) -> bool:
    return bool(user.is_superuser or user.has_perm_code(code))


class JobPlanningView(PermissionRequiredMixin, View):
    """Daily per-shift and weekly Mon-Sun job planning board (FR-JOB-03)."""

    permission_required = "job.view"
    template_name = "jobs/planning.html"

    def get(self, request):
        mode = "week" if request.GET.get("mode") == "week" else "day"
        target_date = parse_date_param(request.GET.get("date"))
        context = get_planning_data(target_date, mode=mode)
        context["can_create"] = _has_perm(request.user, "job.create")
        return render(request, self.template_name, context)


class JobCreateView(PermissionRequiredMixin, View):
    """Create a job with optional template prefill (FR-JOB-01, BR-10)."""

    permission_required = "job.create"
    template_name = "jobs/job_form.html"

    def get(self, request):
        initial = {"work_date": today_jakarta()}
        template_id = request.GET.get("template")
        selected_template = None
        if template_id and template_id.isdigit():
            selected_template = JobTemplate.objects.filter(
                pk=int(template_id), is_active=True
            ).first()
            if selected_template:
                initial.update(
                    {
                        "template": selected_template,
                        "title": selected_template.name,
                        "description": selected_template.description,
                        "equipment": selected_template.default_equipment,
                        "functional_location": selected_template.default_location,
                    }
                )
        form = JobForm(initial=initial)
        return render(
            request,
            self.template_name,
            {"form": form, "is_edit": False, "selected_template": selected_template},
        )

    def post(self, request):
        form = JobForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form, "is_edit": False})

        data = form.cleaned_data
        try:
            job, off_roster = create_job(
                title=data["title"],
                description=data["description"],
                template=data["template"],
                equipment=data["equipment"],
                functional_location=data["functional_location"],
                work_date=data["work_date"],
                shift=data["shift"],
                assignees=list(data["assignees"]),
                actor=request.user,
                request=request,
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return render(request, self.template_name, {"form": form, "is_edit": False})

        messages.success(
            request, _("Job %(number)s created.") % {"number": job.number}
        )
        _warn_off_roster(request, off_roster)
        return redirect("job_detail", pk=job.pk)


class JobDetailView(PermissionRequiredMixin, View):
    """Job detail with status transitions, readiness checklists, history, photos."""

    permission_required = "job.view"
    template_name = "jobs/job_detail.html"

    def get(self, request, pk: int):
        job = get_object_or_404(
            Job.objects.select_related(
                "shift", "equipment", "functional_location", "template"
            ).prefetch_related(
                "assignees__personnel",
                "material_items__material",
                "tool_items__tool",
                "status_events__changed_by",
            ),
            pk=pk,
        )
        attachments = list(
            Attachment.objects.filter(job=job)
            .defer("payload_b64")
            .order_by("created_at", "id")
        )
        status_choices = []
        for target in sorted(ALLOWED_TRANSITIONS.get(job.status, set())):
            perm = required_permission_for_transition(job.status, target)
            if _has_perm(request.user, perm):
                status_choices.append((target, Job.Status(target).label))

        context = {
            "job": job,
            "attachments": attachments,
            "readiness_pct": compute_readiness_percent(job),
            "status_choices": status_choices,
            "status_form": JobStatusForm(),
            "material_form": JobMaterialAddForm(),
            "tool_form": JobToolAddForm(),
            "can_edit": _has_perm(request.user, "job.edit"),
            "can_checklist": _has_perm(request.user, "job.checklist_update"),
        }
        return render(request, self.template_name, context)


class JobEditView(PermissionRequiredMixin, View):
    """Edit job details and assignees with optimistic lock (FR-JOB-04, BR-09)."""

    permission_required = "job.edit"
    template_name = "jobs/job_form.html"

    def get(self, request, pk: int):
        job = get_object_or_404(Job.objects.prefetch_related("assignees"), pk=pk)
        form = JobForm(
            initial={
                "template": job.template_id,
                "title": job.title,
                "description": job.description,
                "equipment": job.equipment_id,
                "functional_location": job.functional_location_id,
                "work_date": job.work_date,
                "shift": job.shift_id,
                "assignees": [a.personnel_id for a in job.assignees.all()],
                "version": job.version,
            }
        )
        return render(request, self.template_name, {"form": form, "is_edit": True, "job": job})

    def post(self, request, pk: int):
        job = get_object_or_404(Job, pk=pk)
        form = JobForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form, "is_edit": True, "job": job})

        data = form.cleaned_data
        try:
            updated, off_roster = update_job(
                job,
                title=data["title"],
                description=data["description"],
                equipment=data["equipment"],
                functional_location=data["functional_location"],
                work_date=data["work_date"],
                shift=data["shift"],
                assignees=list(data["assignees"]),
                actor=request.user,
                expected_version=data.get("version"),
                request=request,
            )
        except (JobConflictError, ValidationError) as exc:
            messages.warning(request, str(exc))
            return render(request, self.template_name, {"form": form, "is_edit": True, "job": job})

        messages.success(request, _("Job %(number)s updated.") % {"number": updated.number})
        _warn_off_roster(request, off_roster)
        return redirect("job_detail", pk=updated.pk)


class JobStatusUpdateView(View):
    """Transition job status enforcing per-transition permission (BR-05, BR-14)."""

    def post(self, request, pk: int):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login

            return redirect_to_login(request.get_full_path())

        job = get_object_or_404(Job, pk=pk)
        to_status = request.POST.get("to_status", "").strip().upper()
        perm = required_permission_for_transition(job.status, to_status)
        if not _has_perm(request.user, perm):
            raise PermissionDenied

        reason = request.POST.get("reason", "")
        photos = request.FILES.getlist("photos")
        try:
            transition_job_status(
                job,
                to_status,
                request.user,
                reason=reason,
                photos=photos,
                request=request,
            )
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
            return redirect("job_detail", pk=job.pk)

        messages.success(
            request,
            _("Job %(number)s status updated to %(status)s.")
            % {"number": job.number, "status": Job.Status(to_status).label},
        )
        return redirect("job_detail", pk=job.pk)


class JobMaterialToggleView(PermissionRequiredMixin, View):
    """Toggle a material checklist item Siap/Belum (FR-JOB-02)."""

    permission_required = "job.checklist_update"

    def post(self, request, pk: int, item_id: int):
        item = get_object_or_404(JobMaterial, pk=item_id, job_id=pk)
        toggle_material_ready(item, request.user, request=request)
        return redirect("job_detail", pk=pk)


class JobToolToggleView(PermissionRequiredMixin, View):
    """Toggle a tool checklist item Siap/Belum (FR-JOB-02)."""

    permission_required = "job.checklist_update"

    def post(self, request, pk: int, item_id: int):
        item = get_object_or_404(JobTool, pk=item_id, job_id=pk)
        toggle_tool_ready(item, request.user, request=request)
        return redirect("job_detail", pk=pk)


class JobMaterialAddView(PermissionRequiredMixin, View):
    """Add a material checklist row to a job."""

    permission_required = "job.edit"

    def post(self, request, pk: int):
        job = get_object_or_404(Job, pk=pk)
        form = JobMaterialAddForm(request.POST)
        if form.is_valid():
            add_job_material(
                job, form.cleaned_data["material"], form.cleaned_data["qty"], request.user, request
            )
            messages.success(request, _("Material checklist item added."))
        else:
            messages.error(request, _("Invalid material or quantity."))
        return redirect("job_detail", pk=pk)


class JobMaterialRemoveView(PermissionRequiredMixin, View):
    """Remove a material checklist row from a job."""

    permission_required = "job.edit"

    def post(self, request, pk: int, item_id: int):
        item = get_object_or_404(JobMaterial, pk=item_id, job_id=pk)
        before = {"job_id": pk, "material_id": item.material_id, "qty": str(item.qty)}
        item.delete()
        record(request.user, "job.checklist_remove", "JobMaterial", item_id, before, None, request)
        messages.success(request, _("Material checklist item removed."))
        return redirect("job_detail", pk=pk)


class JobToolAddView(PermissionRequiredMixin, View):
    """Add a tool checklist row to a job."""

    permission_required = "job.edit"

    def post(self, request, pk: int):
        job = get_object_or_404(Job, pk=pk)
        form = JobToolAddForm(request.POST)
        if form.is_valid():
            add_job_tool(
                job, form.cleaned_data["tool"], form.cleaned_data["qty"], request.user, request
            )
            messages.success(request, _("Tool checklist item added."))
        else:
            messages.error(request, _("Invalid tool or quantity."))
        return redirect("job_detail", pk=pk)


class JobToolRemoveView(PermissionRequiredMixin, View):
    """Remove a tool checklist row from a job."""

    permission_required = "job.edit"

    def post(self, request, pk: int, item_id: int):
        item = get_object_or_404(JobTool, pk=item_id, job_id=pk)
        before = {"job_id": pk, "tool_id": item.tool_id, "qty": str(item.qty)}
        item.delete()
        record(request.user, "job.checklist_remove", "JobTool", item_id, before, None, request)
        messages.success(request, _("Tool checklist item removed."))
        return redirect("job_detail", pk=pk)


class JobAttachmentView(PermissionRequiredMixin, View):
    """Serve a compressed attachment image on demand (BR-14)."""

    permission_required = "job.view"

    def get(self, request, pk: int):
        attachment = get_object_or_404(Attachment, pk=pk)
        raw = base64.b64decode(attachment.payload_b64)
        response = HttpResponse(raw, content_type=attachment.content_type)
        response["Cache-Control"] = "private, max-age=3600"
        return response
