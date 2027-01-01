"""Thin job views: authorize, call services, render (FR-JOB-01..08, BR-14)."""
import base64

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views import View
from django.views.generic import ListView

from apps.accounts.permissions import PermissionRequiredMixin
from apps.audit.services import record
from apps.core.datatables import ServerSideDataTableMixin
from apps.master.models import Equipment, FunctionalLocation, JobTemplate, Personnel, Shift
from apps.roster.services import parse_date_param, today_jakarta, week_start_for

from .carry_over import (
    compute_completion_percent,
    filter_jobs_queryset,
    reactivate_pending_job,
    update_handover_note,
)
from .excel import generate_job_template, import_jobs_xlsx
from .forms import JobForm, JobMaterialAddForm, JobStatusForm, JobToolAddForm
from .models import Attachment, Job, JobCarryOver, JobMaterial, JobTool
from .services import (
    ALLOWED_TRANSITIONS,
    JobConflictError,
    add_job_material,
    add_job_tool,
    compute_readiness_percent,
    create_job,
    get_active_teams_with_counts,
    get_on_roster_personnel,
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
        context["can_import"] = _has_perm(request.user, "job.import")
        return render(request, self.template_name, context)


def _roster_grid_url(work_date) -> str:
    return f"{reverse('roster_grid')}?week={week_start_for(work_date).isoformat()}"


def _form_selected_date_and_shift(form):
    raw_date = form["work_date"].value()
    work_date = parse_date_param(str(raw_date)) if raw_date else today_jakarta()
    raw_shift = form["shift"].value()
    shift = None
    if raw_shift not in (None, ""):
        try:
            shift = Shift.objects.filter(pk=int(raw_shift), is_active=True).first()
        except (TypeError, ValueError):
            shift = None
    if shift is None:
        shift = form.fields["shift"].queryset.first()
    return work_date, shift


def _build_job_form_context(form, *, is_edit: bool, job=None, selected_template=None) -> dict:
    work_date, shift = _form_selected_date_and_shift(form)
    roster_personnel = (
        get_on_roster_personnel(work_date, shift) if shift is not None else []
    )
    use_roster_val = form["use_roster"].value()
    return {
        "form": form,
        "is_edit": is_edit,
        "job": job,
        "selected_template": selected_template,
        "use_roster": bool(use_roster_val),
        "roster_personnel": roster_personnel,
        "roster_url": _roster_grid_url(work_date),
        "preview_date": work_date,
        "preview_shift": shift,
        "teams": get_active_teams_with_counts(),
    }


def _resolve_form_assignees(form) -> list[Personnel] | None:
    data = form.cleaned_data
    if data.get("use_roster"):
        roster_people = get_on_roster_personnel(data["work_date"], data["shift"])
        if not roster_people:
            form.add_error(
                "assignees",
                _(
                    "No roster schedule found for this date and shift. "
                    "Please create a roster first or uncheck "
                    "'Select all on-roster' to assign manually."
                ),
            )
            return None
        return roster_people
    return list(data["assignees"])


class JobRosterPreviewView(View):
    """Return JSON preview of active personnel rostered on (work_date, shift)."""

    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({"error": _("Authentication required.")}, status=401)
        if not (
            _has_perm(request.user, "job.create")
            or _has_perm(request.user, "job.edit")
        ):
            return JsonResponse({"error": _("Permission denied.")}, status=403)

        work_date = parse_date_param(request.GET.get("work_date"))
        shift_id = request.GET.get("shift")
        shift = None
        if shift_id and shift_id.isdigit():
            shift = Shift.objects.filter(pk=int(shift_id), is_active=True).first()
        if shift is None:
            return JsonResponse({"error": _("Invalid shift.")}, status=400)

        people = get_on_roster_personnel(work_date, shift)
        return JsonResponse(
            {
                "work_date": work_date.isoformat(),
                "shift_code": shift.code,
                "shift_name": shift.name,
                "roster_url": _roster_grid_url(work_date),
                "personnel": [
                    {
                        "id": p.pk,
                        "name": p.name,
                        "code": p.code,
                        "team_name": p.team.name if p.team_id else "",
                    }
                    for p in people
                ],
            }
        )


class JobCreateView(PermissionRequiredMixin, View):
    """Create a job with optional template prefill (FR-JOB-01, BR-10)."""

    permission_required = "job.create"
    template_name = "jobs/job_form.html"

    def get(self, request):
        first_shift = Shift.objects.filter(is_active=True).order_by("order").first()
        initial = {"work_date": today_jakarta(), "use_roster": True}
        if first_shift is not None:
            initial["shift"] = first_shift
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
        context = _build_job_form_context(
            form, is_edit=False, selected_template=selected_template
        )
        return render(request, self.template_name, context)

    def post(self, request):
        form = JobForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=False),
            )

        assignees = _resolve_form_assignees(form)
        if assignees is None:
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=False),
            )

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
                assignees=assignees,
                actor=request.user,
                request=request,
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=False),
            )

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
                "carry_overs__from_shift",
                "carry_overs__to_shift",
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
                "use_roster": False,
                "version": job.version,
            }
        )
        return render(
            request,
            self.template_name,
            _build_job_form_context(form, is_edit=True, job=job),
        )

    def post(self, request, pk: int):
        job = get_object_or_404(Job, pk=pk)
        form = JobForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=True, job=job),
            )

        assignees = _resolve_form_assignees(form)
        if assignees is None:
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=True, job=job),
            )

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
                assignees=assignees,
                actor=request.user,
                expected_version=data.get("version"),
                request=request,
            )
        except (JobConflictError, ValidationError) as exc:
            messages.warning(request, str(exc))
            return render(
                request,
                self.template_name,
                _build_job_form_context(form, is_edit=True, job=job),
            )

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


class JobHandoverNoteView(PermissionRequiredMixin, View):
    """Update optional manual handover note on a carry-over record (BR-04)."""

    permission_required = "job.edit"

    def post(self, request, pk: int, carry_id: int):
        carry = get_object_or_404(JobCarryOver, pk=carry_id, job_id=pk)
        note = request.POST.get("manual_note", "")
        update_handover_note(carry, note, request.user, request=request)
        messages.success(request, _("Handover note saved."))
        return redirect("job_detail", pk=pk)


class PendingBacklogView(PermissionRequiredMixin, View):
    """Pending job backlog with reactivation form (FR-JOB-08)."""

    permission_required = "job.view"
    template_name = "jobs/pending.html"

    def get(self, request):
        jobs = list(
            Job.objects.filter(status=Job.Status.PENDING)
            .select_related("shift", "equipment", "functional_location")
            .prefetch_related("assignees__personnel")
            .order_by("work_date", "number")
        )
        shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
        return render(
            request,
            self.template_name,
            {
                "jobs": jobs,
                "shifts": shifts,
                "today": today_jakarta(),
                "can_reactivate": _has_perm(request.user, "job.status_update"),
            },
        )


class JobReactivateView(PermissionRequiredMixin, View):
    """Reactivate a Pending job onto a chosen date and shift (FR-JOB-08)."""

    permission_required = "job.status_update"

    def post(self, request, pk: int):
        job = get_object_or_404(Job, pk=pk)
        target_date = parse_date_param(request.POST.get("work_date"))
        shift = get_object_or_404(Shift, pk=request.POST.get("shift"), is_active=True)
        note = request.POST.get("note", "")
        try:
            reactivate_pending_job(
                job, target_date, shift, request.user, note=note, request=request
            )
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
            return redirect("job_pending_backlog")
        messages.success(
            request,
            _("Job %(number)s reactivated to %(date)s %(shift)s.")
            % {"number": job.number, "date": target_date.isoformat(), "shift": shift.code},
        )
        return redirect("job_detail", pk=job.pk)


class JobSearchView(ServerSideDataTableMixin, PermissionRequiredMixin, ListView):
    """Filter and search jobs across dates, shifts, status, equipment, floc, staff."""

    permission_required = "job.view"
    model = Job
    template_name = "jobs/search.html"
    context_object_name = "jobs"
    paginate_by = 25
    datatable_order_fields = ("work_date", "shift__order", "number", "status")

    def get_queryset(self):
        return filter_jobs_queryset(self.request.GET)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "completion_pct": compute_completion_percent(list(self.get_queryset())),
                "params": self.request.GET,
                "shifts": Shift.objects.filter(is_active=True).order_by("order"),
                "statuses": Job.Status.choices,
                "equipments": Equipment.objects.filter(is_active=True).order_by("code"),
                "flocs": FunctionalLocation.objects.filter(is_active=True).order_by("code"),
                "personnel_list": Personnel.objects.filter(is_active=True).order_by("name"),
            }
        )
        return context


class JobImportView(PermissionRequiredMixin, View):
    """Upload and atomically import a 3-sheet job Excel file (FR-JOB-11)."""

    permission_required = "job.import"
    template_name = "jobs/import.html"

    def get(self, request):
        return render(request, self.template_name, {"result": None, "batch": None})

    def post(self, request):
        uploaded = request.FILES.get("file")
        if uploaded is None:
            messages.error(request, _("Please choose an .xlsx file to upload."))
            return render(request, self.template_name, {"result": None, "batch": None})

        result, batch = import_jobs_xlsx(uploaded, request.user, request=request)
        if result.ok:
            messages.success(
                request,
                _("Imported %(jobs)d jobs, %(mats)d materials, %(tools)d tools.")
                % {
                    "jobs": result.counts.get("job", 0),
                    "mats": result.counts.get("job_material", 0),
                    "tools": result.counts.get("job_tool", 0),
                },
            )
        else:
            messages.error(
                request,
                _("Import rejected with %(count)d error(s). Nothing was saved.")
                % {"count": len(result.errors)},
            )
        return render(request, self.template_name, {"result": result, "batch": batch})


class JobImportTemplateView(PermissionRequiredMixin, View):
    """Download the standard v1 3-sheet job Excel template (FR-JOB-11)."""

    permission_required = "job.import"

    def get(self, request):
        stream = generate_job_template()
        response = HttpResponse(
            stream.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="job-template-v1.xlsx"'
        return response
