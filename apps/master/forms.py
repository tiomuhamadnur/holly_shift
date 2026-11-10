"""Personnel create/edit form (FR-MD-01)."""
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Personnel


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
