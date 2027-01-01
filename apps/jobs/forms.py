"""Forms for creating/editing jobs, status transitions, and checklists."""
from decimal import Decimal

from django import forms
from django.utils.translation import gettext_lazy as _

from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    Material,
    Personnel,
    Shift,
    Tool,
)

from .models import Job


class JobForm(forms.Form):
    """Create or edit a job (FR-JOB-01, FR-JOB-04)."""

    template = forms.ModelChoiceField(
        queryset=JobTemplate.objects.filter(is_active=True).order_by("code"),
        required=False,
        empty_label=_("— No template —"),
    )
    title = forms.CharField(max_length=200)
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
    equipment = forms.ModelChoiceField(
        queryset=Equipment.objects.filter(is_active=True).order_by("code"),
        required=False,
        empty_label=_("— None —"),
    )
    functional_location = forms.ModelChoiceField(
        queryset=FunctionalLocation.objects.filter(is_active=True).order_by("code"),
        required=False,
        empty_label=_("— None —"),
    )
    work_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    shift = forms.ModelChoiceField(
        queryset=Shift.objects.filter(is_active=True).order_by("order"),
    )
    assignees = forms.ModelMultipleChoiceField(
        queryset=Personnel.objects.select_related("team")
        .filter(is_active=True)
        .order_by("name", "code"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        error_messages={"required": _("Assign at least one personnel.")},
    )
    use_roster = forms.BooleanField(required=False)
    version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("use_roster") and not cleaned.get("assignees"):
            self.add_error("assignees", _("Assign at least one personnel."))
        return cleaned


class JobStatusForm(forms.Form):
    """Status transition form with optional reason and up to 3 photos."""

    to_status = forms.ChoiceField(choices=Job.Status.choices)
    reason = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), required=False)


class JobMaterialAddForm(forms.Form):
    """Add a material item to a job's readiness checklist."""

    material = forms.ModelChoiceField(
        queryset=Material.objects.filter(is_active=True).order_by("code"),
    )
    qty = forms.DecimalField(
        min_value=Decimal("0.01"),
        max_digits=10,
        decimal_places=2,
        initial=Decimal("1.00"),
    )


class JobToolAddForm(forms.Form):
    """Add a tool item to a job's readiness checklist."""

    tool = forms.ModelChoiceField(
        queryset=Tool.objects.filter(is_active=True).order_by("code"),
    )
    qty = forms.DecimalField(
        min_value=Decimal("0.01"),
        max_digits=10,
        decimal_places=2,
        initial=Decimal("1.00"),
    )
