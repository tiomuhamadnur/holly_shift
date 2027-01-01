"""Reusable master-data list and personnel UI (FR-MD-01, FR-MD-08)."""
from django.contrib import messages
from django.db.models import Count, Prefetch, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from apps.accounts.permissions import PermissionRequiredMixin
from apps.core.datatables import ServerSideDataTableMixin

from .forms import (
    EquipmentForm,
    FunctionalLocationForm,
    JobTemplateForm,
    JobTemplateMaterialFormSet,
    JobTemplateToolFormSet,
    MaterialForm,
    PersonnelForm,
    ShiftForm,
    TeamForm,
    ToolForm,
)
from .models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    Material,
    Personnel,
    Shift,
    Team,
    Tool,
)
from .services import (
    create_equipment,
    create_functional_location,
    create_job_template,
    create_material,
    create_personnel,
    create_team,
    create_tool,
    set_equipment_active,
    set_functional_location_active,
    set_job_template_active,
    set_material_active,
    set_personnel_active,
    set_team_active,
    set_tool_active,
    update_equipment,
    update_functional_location,
    update_job_template,
    update_material,
    update_personnel,
    update_shift,
    update_team,
    update_tool,
)


class MasterListMixin(ServerSideDataTableMixin, PermissionRequiredMixin, ListView):
    """List mixin with search, filters, active status and pagination."""

    permission_required = "master.view"
    paginate_by = 25
    search_fields: tuple[str, ...] = ()
    filter_fields: dict[str, str] = {}
    filter_choices: dict[str, tuple] = {}
    filter_labels: dict[str, str] = {}
    active_field = "is_active"
    search_placeholder = gettext_lazy("Code or name")
    active_choices = (
        ("", gettext_lazy("All")),
        ("1", gettext_lazy("Active")),
        ("0", gettext_lazy("Inactive")),
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query and self.search_fields:
            matches = Q()
            for field in self.search_fields:
                matches |= Q(**{f"{field}__icontains": query})
            queryset = queryset.filter(matches)

        for param, field in self.filter_fields.items():
            value = self.request.GET.get(param, "")
            if value:
                queryset = queryset.filter(**{field: value})

        active = self.request.GET.get("active", "")
        if active in {"0", "1"}:
            queryset = queryset.filter(**{self.active_field: active == "1"})
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = getattr(self, "page_title", "")
        context["page_description"] = getattr(self, "page_description", "")
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["active_filter"] = self.request.GET.get("active", "")
        context["active_choices"] = self.active_choices
        context["filters"] = [
            {
                "name": name,
                "label": self.filter_labels.get(name, name),
                "choices": choices,
                "value": self.request.GET.get(name, ""),
            }
            for name, choices in self.filter_choices.items()
        ]
        return context


class PersonnelListView(MasterListMixin):
    model = Personnel
    template_name = "master/personnel_list.html"
    context_object_name = "personnel_list"
    page_title = gettext_lazy("Personnel")
    page_description = gettext_lazy("Organic and TAD staff available for rosters.")
    search_fields = ("code", "name", "position", "phone")
    search_placeholder = gettext_lazy("Code, name, position or phone")
    filter_fields = {"type": "type"}
    filter_choices = {"type": Personnel.Type.choices}
    filter_labels = {"type": gettext_lazy("Type")}


class PersonnelCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = Personnel
    form_class = PersonnelForm
    template_name = "master/personnel_form.html"
    success_url = reverse_lazy("personnel_list")

    def form_valid(self, form):
        self.object = create_personnel(
            data=form.cleaned_data, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Personnel created."))
        return HttpResponseRedirect(self.get_success_url())


class PersonnelUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Personnel
    form_class = PersonnelForm
    template_name = "master/personnel_form.html"
    success_url = reverse_lazy("personnel_list")

    def form_valid(self, form):
        self.object = update_personnel(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Personnel updated."))
        return HttpResponseRedirect(self.get_success_url())


class TeamListView(MasterListMixin):
    model = Team
    template_name = "master/team_list.html"
    context_object_name = "team_list"
    page_title = gettext_lazy("Teams")
    page_description = gettext_lazy("Squad templates for fast shift roster assignment.")
    search_fields = ("code", "name", "description")

    def get_queryset(self):
        active_members_qs = Personnel.objects.filter(is_active=True).order_by("name", "code")
        return (
            super()
            .get_queryset()
            .annotate(member_count=Count("members", filter=Q(members__is_active=True)))
            .prefetch_related(
                Prefetch("members", queryset=active_members_qs, to_attr="active_members")
            )
            .order_by("name", "code")
        )


class TeamCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = Team
    form_class = TeamForm
    template_name = "master/team_form.html"
    success_url = reverse_lazy("team_list")

    def form_valid(self, form):
        self.object = create_team(form=form, actor=self.request.user, request=self.request)
        messages.success(self.request, _("Team created."))
        return HttpResponseRedirect(self.get_success_url())


class TeamUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Team
    form_class = TeamForm
    template_name = "master/team_form.html"
    success_url = reverse_lazy("team_list")

    def form_valid(self, form):
        self.object = update_team(
            team=self.object, form=form, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Team updated."))
        return HttpResponseRedirect(self.get_success_url())


class TeamToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk: int):
        team = get_object_or_404(Team, pk=pk)
        updated = set_team_active(
            team=team, is_active=not team.is_active, actor=request.user, request=request
        )
        label = _("Team activated.") if updated.is_active else _("Team deactivated.")
        messages.success(request, label)
        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}
        ):
            return redirect(next_url)
        return redirect("team_list")


class FunctionalLocationListView(MasterListMixin):
    model = FunctionalLocation
    template_name = "master/functional_location_list.html"
    context_object_name = "floc_list"
    page_title = gettext_lazy("Functional locations")
    page_description = gettext_lazy("Asset locations, optionally nested under a parent.")
    search_fields = ("code", "name", "parent__code", "parent__name")

    def get_queryset(self):
        return super().get_queryset().select_related("parent")


class FunctionalLocationCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = FunctionalLocation
    form_class = FunctionalLocationForm
    template_name = "master/functional_location_form.html"
    success_url = reverse_lazy("floc_list")

    def form_valid(self, form):
        self.object = create_functional_location(
            data=form.cleaned_data, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Functional location created."))
        return HttpResponseRedirect(self.get_success_url())


class FunctionalLocationUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = FunctionalLocation
    form_class = FunctionalLocationForm
    template_name = "master/functional_location_form.html"
    success_url = reverse_lazy("floc_list")

    def form_valid(self, form):
        self.object = update_functional_location(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Functional location updated."))
        return HttpResponseRedirect(self.get_success_url())


class FunctionalLocationToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        floc = get_object_or_404(FunctionalLocation, pk=pk)
        is_active = not floc.is_active
        set_functional_location_active(
            floc, is_active, actor=request.user, request=request
        )
        if is_active:
            messages.success(request, _("Functional location activated."))
        else:
            messages.success(request, _("Functional location deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("floc_list")


class EquipmentListView(MasterListMixin):
    model = Equipment
    template_name = "master/equipment_list.html"
    context_object_name = "equipment_list"
    page_title = gettext_lazy("Equipment")
    page_description = gettext_lazy("Assets and machines with optional default locations.")
    search_fields = ("code", "name", "category", "default_location__code", "default_location__name")

    def get_queryset(self):
        return super().get_queryset().select_related("default_location")


class EquipmentCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = Equipment
    form_class = EquipmentForm
    template_name = "master/equipment_form.html"
    success_url = reverse_lazy("equipment_list")

    def form_valid(self, form):
        self.object = create_equipment(
            data=form.cleaned_data, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Equipment created."))
        return HttpResponseRedirect(self.get_success_url())


class EquipmentUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Equipment
    form_class = EquipmentForm
    template_name = "master/equipment_form.html"
    success_url = reverse_lazy("equipment_list")

    def form_valid(self, form):
        self.object = update_equipment(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Equipment updated."))
        return HttpResponseRedirect(self.get_success_url())


class EquipmentToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        equipment = get_object_or_404(Equipment, pk=pk)
        is_active = not equipment.is_active
        set_equipment_active(
            equipment, is_active, actor=request.user, request=request
        )
        if is_active:
            messages.success(request, _("Equipment activated."))
        else:
            messages.success(request, _("Equipment deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("equipment_list")


class MaterialListView(MasterListMixin):
    model = Material
    template_name = "master/material_list.html"
    context_object_name = "material_list"
    page_title = gettext_lazy("Materials")
    page_description = gettext_lazy("Consumable materials used in job checklists.")
    search_fields = ("code", "name", "unit")


class MaterialCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = Material
    form_class = MaterialForm
    template_name = "master/material_form.html"
    success_url = reverse_lazy("material_list")

    def form_valid(self, form):
        self.object = create_material(
            data=form.cleaned_data, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Material created."))
        return HttpResponseRedirect(self.get_success_url())


class MaterialUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Material
    form_class = MaterialForm
    template_name = "master/material_form.html"
    success_url = reverse_lazy("material_list")

    def form_valid(self, form):
        self.object = update_material(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Material updated."))
        return HttpResponseRedirect(self.get_success_url())


class MaterialToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        material = get_object_or_404(Material, pk=pk)
        is_active = not material.is_active
        set_material_active(
            material, is_active, actor=request.user, request=request
        )
        if is_active:
            messages.success(request, _("Material activated."))
        else:
            messages.success(request, _("Material deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("material_list")


class ToolListView(MasterListMixin):
    model = Tool
    template_name = "master/tool_list.html"
    context_object_name = "tool_list"
    page_title = gettext_lazy("Tools")
    page_description = gettext_lazy("Reusable tools tracked in job checklists.")
    search_fields = ("code", "name", "unit")


class ToolCreateView(PermissionRequiredMixin, CreateView):
    permission_required = "master.manage"
    model = Tool
    form_class = ToolForm
    template_name = "master/tool_form.html"
    success_url = reverse_lazy("tool_list")

    def form_valid(self, form):
        self.object = create_tool(
            data=form.cleaned_data, actor=self.request.user, request=self.request
        )
        messages.success(self.request, _("Tool created."))
        return HttpResponseRedirect(self.get_success_url())


class ToolUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Tool
    form_class = ToolForm
    template_name = "master/tool_form.html"
    success_url = reverse_lazy("tool_list")

    def form_valid(self, form):
        self.object = update_tool(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Tool updated."))
        return HttpResponseRedirect(self.get_success_url())


class ToolToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        tool = get_object_or_404(Tool, pk=pk)
        is_active = not tool.is_active
        set_tool_active(tool, is_active, actor=request.user, request=request)
        if is_active:
            messages.success(request, _("Tool activated."))
        else:
            messages.success(request, _("Tool deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("tool_list")


class JobTemplateListView(MasterListMixin):
    model = JobTemplate
    template_name = "master/job_template_list.html"
    context_object_name = "template_list"
    page_title = gettext_lazy("Job templates")
    page_description = gettext_lazy(
        "Reusable job plans with default equipment, location, materials and tools."
    )
    search_fields = (
        "code",
        "name",
        "description",
        "default_equipment__code",
        "default_location__code",
    )

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("default_equipment", "default_location")
            .annotate(
                material_count=Count("material_items", distinct=True),
                tool_count=Count("tool_items", distinct=True),
            )
            .order_by("code")
        )


class JobTemplateFormMixin(PermissionRequiredMixin, View):
    permission_required = "master.manage"
    template_name = "master/job_template_form.html"

    def _build_forms(self, request=None, instance=None):
        data = request.POST if request is not None else None
        form = JobTemplateForm(data=data, instance=instance)
        material_formset = JobTemplateMaterialFormSet(
            data=data, instance=instance, prefix="materials"
        )
        tool_formset = JobTemplateToolFormSet(
            data=data, instance=instance, prefix="tools"
        )
        return form, material_formset, tool_formset

    def _render(self, request, form, material_formset, tool_formset):
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "material_formset": material_formset,
                "tool_formset": tool_formset,
            },
        )


class JobTemplateCreateView(JobTemplateFormMixin):
    def get(self, request):
        form, material_formset, tool_formset = self._build_forms()
        return self._render(request, form, material_formset, tool_formset)

    def post(self, request):
        form, material_formset, tool_formset = self._build_forms(request=request)
        if form.is_valid() and material_formset.is_valid() and tool_formset.is_valid():
            create_job_template(
                form=form,
                material_formset=material_formset,
                tool_formset=tool_formset,
                actor=request.user,
                request=request,
            )
            messages.success(request, _("Job template created."))
            return redirect("job_template_list")
        return self._render(request, form, material_formset, tool_formset)


class JobTemplateUpdateView(JobTemplateFormMixin):
    def get(self, request, pk):
        template = get_object_or_404(JobTemplate, pk=pk)
        form, material_formset, tool_formset = self._build_forms(instance=template)
        return self._render(request, form, material_formset, tool_formset)

    def post(self, request, pk):
        template = get_object_or_404(JobTemplate, pk=pk)
        form, material_formset, tool_formset = self._build_forms(
            request=request, instance=template
        )
        if form.is_valid() and material_formset.is_valid() and tool_formset.is_valid():
            update_job_template(
                template,
                form=form,
                material_formset=material_formset,
                tool_formset=tool_formset,
                actor=request.user,
                request=request,
            )
            messages.success(request, _("Job template updated."))
            return redirect("job_template_list")
        return self._render(request, form, material_formset, tool_formset)


class JobTemplateToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        template = get_object_or_404(JobTemplate, pk=pk)
        is_active = not template.is_active
        set_job_template_active(template, is_active, actor=request.user, request=request)
        if is_active:
            messages.success(request, _("Job template activated."))
        else:
            messages.success(request, _("Job template deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("job_template_list")


class ShiftListView(MasterListMixin):
    model = Shift
    template_name = "master/shift_list.html"
    context_object_name = "shift_list"
    page_title = gettext_lazy("Shifts")
    page_description = gettext_lazy("Operating shift definitions and overlap windows.")
    search_fields = ("code", "name")


class ShiftUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = "master.manage"
    model = Shift
    form_class = ShiftForm
    template_name = "master/shift_form.html"
    success_url = reverse_lazy("shift_list")

    def form_valid(self, form):
        self.object = update_shift(
            self.object,
            data=form.cleaned_data,
            actor=self.request.user,
            request=self.request,
        )
        messages.success(self.request, _("Shift updated."))
        return HttpResponseRedirect(self.get_success_url())


class PersonnelToggleActiveView(PermissionRequiredMixin, View):
    permission_required = "master.manage"

    def post(self, request, pk):
        personnel = get_object_or_404(Personnel, pk=pk)
        is_active = not personnel.is_active
        set_personnel_active(
            personnel, is_active, actor=request.user, request=request
        )
        if is_active:
            messages.success(request, _("Personnel activated."))
        else:
            messages.success(request, _("Personnel deactivated."))

        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("personnel_list")
