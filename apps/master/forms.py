"""Personnel and shift forms (FR-MD-01, FR-MD-02)."""
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Personnel, Shift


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
