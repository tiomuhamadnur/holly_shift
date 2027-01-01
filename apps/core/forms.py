"""System settings form for Super Admins (FR-SET-01, FR-SET-03)."""
from django import forms

from .models import SystemSetting


class SystemSettingForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            "retention_jobs_months",
            "retention_photos_months",
            "retention_audit_months",
            "retention_action",
            "dashboard_refresh_seconds",
            "display_mode",
            "display_access_mode",
            "display_frame_ancestors",
            "default_language",
            "default_theme",
            "max_photo_kb",
            "max_import_mb",
            "idle_timeout_seconds",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "checkbox")
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault("class", "select select-bordered w-full")
            elif isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("class", "textarea textarea-bordered w-full")
            else:
                widget.attrs.setdefault("class", "input input-bordered w-full")
