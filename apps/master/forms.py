"""Master data forms (FR-MD-01..07)."""
from django import forms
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
    Tool,
)


class PersonnelForm(forms.ModelForm):
    class Meta:
        model = Personnel
        fields = ["code", "name", "type", "position", "phone", "is_active"]
        labels = {
            "code": _("Code"),
            "name": _("Name"),
            "type": _("Type"),
            "position": _("Position"),
            "phone": _("Phone"),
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
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-primary"}),
        }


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
