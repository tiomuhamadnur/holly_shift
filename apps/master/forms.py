"""Master data forms (FR-MD-01..07)."""
from django import forms
from django.db.models import Q
from django.forms import inlineformset_factory
from django.utils.translation import gettext_lazy as _

from .models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    JobTemplateMaterial,
    JobTemplateTool,
    Material,
    Personnel,
    Shift,
    Team,
    Tool,
)


def _active_plus_current(model, current_pk=None, exclude_pk=None):
    """Return active rows plus an already-linked inactive row (BR-12)."""
    condition = Q(is_active=True)
    if current_pk is not None:
        condition |= Q(pk=current_pk)
    queryset = model.objects.filter(condition)
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    return queryset


class PersonnelForm(forms.ModelForm):
    class Meta:
        model = Personnel
        fields = ["code", "name", "type", "position", "phone", "team", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "type": _("Type"),
            "position": _("Position"),
            "phone": _("Phone"),
            "team": _("Team"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "type": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "position": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "phone": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "team": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_team_id = self.instance.team_id if self.instance and self.instance.pk else None
        self.fields["team"].queryset = _active_plus_current(Team, current_pk=current_team_id)
        self.fields["team"].empty_label = _("No team")


class TeamForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=Personnel.objects.none(),
        required=False,
        label=_("Members"),
        widget=forms.SelectMultiple(attrs={"class": "select select-bordered w-full min-h-36"}),
        help_text=_("Each personnel belongs to one primary team. Reassigning moves them here."),
    )

    class Meta:
        model = Team
        fields = ["code", "name", "description", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "description": _("Description"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "description": forms.Textarea(
                attrs={"class": "textarea textarea-bordered w-full", "rows": 2}
            ),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Personnel.objects.filter(is_active=True).order_by("name", "code")
        if self.instance and self.instance.pk:
            qs = Personnel.objects.filter(
                Q(is_active=True) | Q(team_id=self.instance.pk)
            ).order_by("name", "code")
            self.fields["members"].initial = list(
                self.instance.members.values_list("pk", flat=True)
            )
        self.fields["members"].queryset = qs


class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = [
            "code",
            "name",
            "start_time",
            "end_time",
            "spans_midnight",
            "order",
            "is_active",
        ]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "start_time": _("Start time"),
            "end_time": _("End time"),
            "spans_midnight": _("Spans midnight"),
            "order": _("Order"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "start_time": forms.TimeInput(
                attrs={"type": "time", "class": "input input-bordered w-full"}
            ),
            "end_time": forms.TimeInput(
                attrs={"type": "time", "class": "input input-bordered w-full"}
            ),
            "spans_midnight": forms.CheckboxInput(
                attrs={"class": "checkbox checkbox-primary"}
            ),
            "order": forms.NumberInput(attrs={"class": "input input-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["code"].disabled = True


class FunctionalLocationForm(forms.ModelForm):
    class Meta:
        model = FunctionalLocation
        fields = ["code", "name", "parent", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "parent": _("Parent"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "parent": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_pk = self.instance.parent_id if self.instance.pk else None
        self.fields["parent"].queryset = _active_plus_current(
            FunctionalLocation,
            current_pk=current_pk,
            exclude_pk=self.instance.pk,
        )


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ["code", "name", "category", "default_location", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "category": _("Category"),
            "default_location": _("Default location"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "category": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "default_location": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_pk = self.instance.default_location_id if self.instance.pk else None
        self.fields["default_location"].queryset = _active_plus_current(
            FunctionalLocation,
            current_pk=current_pk,
        )


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ["code", "name", "unit", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "unit": _("Unit"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "unit": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }


class ToolForm(forms.ModelForm):
    class Meta:
        model = Tool
        fields = ["code", "name", "unit", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "unit": _("Unit"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "unit": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }


class JobTemplateForm(forms.ModelForm):
    class Meta:
        model = JobTemplate
        fields = [
            "code",
            "name",
            "description",
            "default_equipment",
            "default_location",
            "is_active",
        ]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "description": _("Description"),
            "default_equipment": _("Default equipment"),
            "default_location": _("Default location"),
            "is_active": _("Active"),
        }
        widgets = {
            "code": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "description": forms.Textarea(
                attrs={"class": "textarea textarea-bordered w-full", "rows": 3}
            ),
            "default_equipment": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "default_location": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        eq_pk = self.instance.default_equipment_id if self.instance.pk else None
        floc_pk = self.instance.default_location_id if self.instance.pk else None
        self.fields["default_equipment"].queryset = _active_plus_current(
            Equipment, current_pk=eq_pk
        )
        self.fields["default_location"].queryset = _active_plus_current(
            FunctionalLocation, current_pk=floc_pk
        )


class JobTemplateMaterialForm(forms.ModelForm):
    class Meta:
        model = JobTemplateMaterial
        fields = ["material", "qty"]
        labels = {"material": _("Material"), "qty": _("Qty")}
        widgets = {
            "material": forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "qty": forms.NumberInput(
                attrs={
                    "class": "input input-bordered input-sm w-full font-mono",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_pk = self.instance.material_id if self.instance.pk else None
        self.fields["material"].queryset = _active_plus_current(
            Material, current_pk=current_pk
        )


class JobTemplateToolForm(forms.ModelForm):
    class Meta:
        model = JobTemplateTool
        fields = ["tool", "qty"]
        labels = {"tool": _("Tool"), "qty": _("Qty")}
        widgets = {
            "tool": forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "qty": forms.NumberInput(
                attrs={
                    "class": "input input-bordered input-sm w-full font-mono",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_pk = self.instance.tool_id if self.instance.pk else None
        self.fields["tool"].queryset = _active_plus_current(Tool, current_pk=current_pk)


JobTemplateMaterialFormSet = inlineformset_factory(
    JobTemplate,
    JobTemplateMaterial,
    form=JobTemplateMaterialForm,
    extra=2,
    can_delete=True,
)

JobTemplateToolFormSet = inlineformset_factory(
    JobTemplate,
    JobTemplateTool,
    form=JobTemplateToolForm,
    extra=2,
    can_delete=True,
)
