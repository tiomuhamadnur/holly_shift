"""Thin roster views: authorize, delegate to services, render (FR-RO-01..04)."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views import View

from apps.accounts.permissions import PermissionRequiredMixin
from apps.master.models import Personnel, Team

from .excel import (
    export_roster_xlsx,
    generate_roster_template,
    import_roster_xlsx,
)
from .forms import (
    CopyPreviousWeekForm,
    RosterBulkFillForm,
    RosterCellForm,
    ShiftAssignForm,
    ShiftRemoveForm,
    ShiftReplaceForm,
)
from .services import (
    RosterConflictError,
    assign_personnel_to_shift,
    assign_team_to_shift,
    bulk_fill_roster,
    copy_previous_week,
    get_grid_data,
    get_my_schedule_data,
    get_roster_calendar_data,
    get_shift_board_data,
    parse_date_param,
    remove_personnel_from_shift,
    replace_personnel_in_shift,
    set_roster_cell,
    week_start_for,
)


def _wants_json(request) -> bool:
    accept = request.headers.get("Accept", "")
    return (
        "application/json" in accept
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    )


def _grid_redirect(week_date):
    monday = week_start_for(week_date)
    return redirect(f"{reverse('roster_grid')}?week={monday.isoformat()}")


def _shift_redirect(target_date):
    return redirect(f"{reverse('roster_shift_view')}?date={target_date.isoformat()}")


class RosterGridView(PermissionRequiredMixin, View):
    """Weekly responsive roster grid (personnel x Mon-Sun)."""

    permission_required = "roster.view"
    template_name = "roster/grid.html"

    def get(self, request):
        week_date = parse_date_param(request.GET.get("week"))
        query = request.GET.get("q", "").strip()
        personnel_type = request.GET.get("type", "").strip()
        context = get_grid_data(week_date, query=query, personnel_type=personnel_type)
        context.update(
            {
                "query": query,
                "personnel_type": personnel_type,
                "planner_mode": "weekly",
                "planner_date": context["week_start"],
                "can_edit": request.user.is_superuser
                or request.user.has_perm_code("roster.edit"),
                "can_import": request.user.is_superuser
                or request.user.has_perm_code("roster.import"),
                "teams": Team.objects.filter(is_active=True).order_by("name", "code"),
            }
        )
        return render(request, self.template_name, context)


class RosterCalendarView(PermissionRequiredMixin, View):
    """Read-only weekly calendar grouped by shift per day (Mon-Sun)."""

    permission_required = "roster.view"
    template_name = "roster/calendar.html"

    def get(self, request):
        week_date = parse_date_param(request.GET.get("week"))
        shift_codes = request.GET.getlist("shift")
        query = request.GET.get("q", "").strip()
        personnel_type = request.GET.get("type", "").strip()
        team_id = request.GET.get("team", "").strip()
        context = get_roster_calendar_data(
            week_date,
            shift_codes=shift_codes or None,
            query=query,
            personnel_type=personnel_type,
            team_id=team_id,
        )
        context["teams"] = Team.objects.filter(is_active=True).order_by("name", "code")
        return render(request, self.template_name, context)


class RosterCellUpdateView(PermissionRequiredMixin, View):
    """Update a single roster cell with optimistic-lock check (FR-RO-02, BR-09)."""

    permission_required = "roster.edit"

    def post(self, request):
        form = RosterCellForm(request.POST)
        if not form.is_valid():
            if _wants_json(request):
                return JsonResponse({"ok": False, "errors": form.errors}, status=400)
            messages.error(request, _("Invalid roster cell data."))
            return redirect("roster_grid")

        data = form.cleaned_data
        personnel = get_object_or_404(Personnel, pk=data["personnel_id"], is_active=True)
        try:
            entry, _created = set_roster_cell(
                personnel,
                data["date"],
                data["shift"],
                request.user,
                expected_version=data.get("version"),
                force=bool(data.get("force")),
                request=request,
            )
        except RosterConflictError as exc:
            current = exc.current
            if _wants_json(request):
                return JsonResponse(
                    {
                        "ok": False,
                        "conflict": True,
                        "message": str(exc),
                        "current_shift": current.shift,
                        "current_version": current.version,
                    },
                    status=409,
                )
            messages.warning(request, str(exc))
            return _grid_redirect(data["date"])

        if _wants_json(request):
            return JsonResponse(
                {
                    "ok": True,
                    "personnel_id": entry.personnel_id,
                    "date": entry.date.isoformat(),
                    "shift": entry.shift,
                    "version": entry.version,
                }
            )
        messages.success(
            request,
            _("%(name)s on %(date)s set to %(shift)s.")
            % {"name": personnel.name, "date": entry.date.isoformat(), "shift": entry.shift},
        )
        return _grid_redirect(data["date"])


class RosterBulkFillView(PermissionRequiredMixin, View):
    """Bulk fill a shift across multiple personnel and a date range (FR-RO-02)."""

    permission_required = "roster.edit"

    def post(self, request):
        form = RosterBulkFillForm(request.POST)
        fallback_week = parse_date_param(request.POST.get("week_start"))
        if not form.is_valid():
            messages.error(request, _("Please check the bulk fill fields and try again."))
            return _grid_redirect(fallback_week)

        data = form.cleaned_data
        personnel_ids = [person.pk for person in data["personnel_ids"]]
        stats = bulk_fill_roster(
            personnel_ids,
            data["start_date"],
            data["end_date"],
            data["shift"],
            request.user,
            request=request,
        )
        messages.success(
            request,
            _("Bulk fill done: %(created)d created, %(updated)d updated, %(unchanged)d unchanged.")
            % stats,
        )
        return _grid_redirect(fallback_week or data["start_date"])


class RosterCopyPreviousView(PermissionRequiredMixin, View):
    """Copy the previous week's roster into the selected week (FR-RO-03)."""

    permission_required = "roster.edit"

    def post(self, request):
        form = CopyPreviousWeekForm(request.POST)
        if not form.is_valid():
            messages.error(request, _("Invalid week selected."))
            return redirect("roster_grid")

        week_date = form.cleaned_data["week_start"]
        overwrite = bool(form.cleaned_data.get("overwrite"))
        stats = copy_previous_week(week_date, request.user, overwrite=overwrite, request=request)
        messages.success(
            request,
            _(
                "Previous week copied: %(created)d created, "
                "%(updated)d updated, %(skipped)d skipped."
            )
            % stats,
        )
        return _grid_redirect(week_date)


class RosterShiftView(PermissionRequiredMixin, View):
    """Per-shift roster view with quick add/remove/replace (FR-RO-04)."""

    permission_required = "roster.view"
    template_name = "roster/shift_view.html"

    def get(self, request):
        target_date = parse_date_param(request.GET.get("date"))
        context = get_shift_board_data(target_date)
        context.update(
            {
                "can_edit": request.user.is_superuser
                or request.user.has_perm_code("roster.edit"),
                "planner_mode": "daily",
                "planner_date": target_date,
            }
        )
        return render(request, self.template_name, context)


class RosterShiftAssignView(PermissionRequiredMixin, View):
    """Quickly add an active personnel to a shift on a given date."""

    permission_required = "roster.edit"

    def post(self, request):
        form = ShiftAssignForm(request.POST)
        if not form.is_valid():
            messages.error(request, _("Invalid shift assignment data."))
            return redirect("roster_shift_view")

        data = form.cleaned_data
        personnel = get_object_or_404(Personnel, pk=data["personnel_id"], is_active=True)
        assign_personnel_to_shift(
            personnel, data["date"], data["shift"], request.user, request=request
        )
        messages.success(
            request,
            _("%(name)s assigned to %(shift)s.") % {"name": personnel.name, "shift": data["shift"]},
        )
        return _shift_redirect(data["date"])


class RosterShiftRemoveView(PermissionRequiredMixin, View):
    """Quickly remove a personnel from their shift (set OFF)."""

    permission_required = "roster.edit"

    def post(self, request):
        form = ShiftRemoveForm(request.POST)
        if not form.is_valid():
            messages.error(request, _("Invalid shift removal request."))
            return redirect("roster_shift_view")

        data = form.cleaned_data
        personnel = get_object_or_404(Personnel, pk=data["personnel_id"], is_active=True)
        remove_personnel_from_shift(personnel, data["date"], request.user, request=request)
        messages.success(
            request,
            _("%(name)s moved to OFF.") % {"name": personnel.name},
        )
        return _shift_redirect(data["date"])


class RosterShiftReplaceView(PermissionRequiredMixin, View):
    """Quickly replace a personnel on a shift with another personnel."""

    permission_required = "roster.edit"

    def post(self, request):
        form = ShiftReplaceForm(request.POST)
        if not form.is_valid():
            messages.error(
                request,
                _("Please choose a different active personnel to replace with."),
            )
            return _shift_redirect(parse_date_param(request.POST.get("date")))

        data = form.cleaned_data
        old_person = get_object_or_404(Personnel, pk=data["old_personnel_id"], is_active=True)
        new_person = get_object_or_404(Personnel, pk=data["new_personnel_id"], is_active=True)
        replace_personnel_in_shift(
            old_person, new_person, data["date"], data["shift"], request.user, request=request
        )
        messages.success(
            request,
            _("%(old)s replaced by %(new)s on %(shift)s.")
            % {"old": old_person.name, "new": new_person.name, "shift": data["shift"]},
        )
        return _shift_redirect(data["date"])


class RosterImportView(PermissionRequiredMixin, View):
    """Upload and atomically import a weekly roster Excel file (FR-RO-05)."""

    permission_required = "roster.import"
    template_name = "roster/import.html"

    def get(self, request):
        return render(request, self.template_name, {"result": None, "batch": None})

    def post(self, request):
        uploaded = request.FILES.get("file")
        if uploaded is None:
            messages.error(request, _("Please choose an .xlsx file to upload."))
            return render(request, self.template_name, {"result": None, "batch": None})

        result, batch = import_roster_xlsx(uploaded, request.user, request=request)
        if result.ok:
            messages.success(
                request,
                _("Roster imported: %(rows)d rows (%(created)d created, %(updated)d updated).")
                % {
                    "rows": result.counts.get("roster_rows", 0),
                    "created": result.counts.get("created_cells", 0),
                    "updated": result.counts.get("updated_cells", 0),
                },
            )
        else:
            messages.error(
                request,
                _("Import rejected with %(count)d error(s). Nothing was saved.")
                % {"count": len(result.errors)},
            )
        return render(request, self.template_name, {"result": result, "batch": batch})


class RosterImportTemplateView(PermissionRequiredMixin, View):
    """Download the standard v1 roster Excel import template (FR-RO-05)."""

    permission_required = "roster.import"

    def get(self, request):
        stream = generate_roster_template()
        response = HttpResponse(
            stream.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="roster-template-v1.xlsx"'
        return response


class RosterExportView(PermissionRequiredMixin, View):
    """Export one week's roster as a sanitized Excel file (FR-RO-05)."""

    permission_required = "roster.view"

    def get(self, request):
        week_date = week_start_for(parse_date_param(request.GET.get("week")))
        stream = export_roster_xlsx(week_date)
        response = HttpResponse(
            stream.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="roster-{week_date.isoformat()}.xlsx"'
        )
        return response


class RosterTeamAssignView(PermissionRequiredMixin, View):
    """Assign all active members of a team to a shift across a date range."""

    permission_required = "roster.edit"

    def post(self, request):
        week_date = parse_date_param(request.POST.get("week_start"))
        team_id = request.POST.get("team_id")
        team = get_object_or_404(Team, pk=team_id, is_active=True)
        shift = (request.POST.get("shift") or "").strip().upper()
        start_date = parse_date_param(request.POST.get("start_date"), fallback=week_date)
        end_date = parse_date_param(request.POST.get("end_date"), fallback=start_date)
        overwrite = request.POST.get("overwrite") == "1"

        try:
            result = assign_team_to_shift(
                team=team,
                shift=shift,
                start_date=start_date,
                end_date=end_date,
                overwrite=overwrite,
                actor=request.user,
                request=request,
            )
        except ValueError as exc:
            messages.error(request, str(exc))
            return _grid_redirect(week_date)

        messages.success(
            request,
            _(
                "Assigned %(team)s (%(members)s active): "
                "%(created)s created, %(updated)s updated, %(skipped)s skipped."
            )
            % {
                "team": team.name,
                "members": result["member_count"],
                "created": result["created"],
                "updated": result["updated"],
                "skipped": result["skipped"],
            },
        )
        return _grid_redirect(week_date)


class MyScheduleView(LoginRequiredMixin, View):
    """Personal schedule calendar (month/week/day) with shifts and assigned jobs (FR-RO-06)."""

    template_name = "roster/my_schedule.html"

    def get(self, request):
        mode = request.GET.get("mode", "").strip().lower()
        week_param = request.GET.get("week")
        date_param = request.GET.get("date")
        if mode not in ("month", "week", "day"):
            mode = "week" if week_param else "month"
        target_date = parse_date_param(date_param or week_param)
        context = get_my_schedule_data(request.user, target_date, mode=mode)
        return render(request, self.template_name, context)
