"""Reusable master-data list and personnel UI (FR-MD-01, FR-MD-08)."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views import View
from django.views.generic import ListView

from apps.accounts.permissions import PermissionRequiredMixin

from .models import Personnel
from .services import set_personnel_active


class MasterListMixin(PermissionRequiredMixin, ListView):
    """List mixin with search, filters, active status and pagination."""

    permission_required = "master.view"
    paginate_by = 25
    search_fields: tuple[str, ...] = ()
    filter_fields: dict[str, str] = {}
    filter_choices: dict[str, tuple] = {}
    filter_labels: dict[str, str] = {}
    active_field = "is_active"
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
    filter_fields = {"type": "type"}
    filter_choices = {"type": Personnel.Type.choices}
    filter_labels = {"type": gettext_lazy("Type")}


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
