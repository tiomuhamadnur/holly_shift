"""Authentication, profile and management forms."""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext_lazy as _

from apps.core.services import get_settings
from apps.master.models import Personnel

from .models import Permission, Role

User = get_user_model()


class EmailOrUsernameAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label=_("Email or username"),
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "autocapitalize": "none",
                "class": "input input-bordered w-full",
            }
        ),
    )
    password = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "current-password",
                "class": "input input-bordered w-full",
            }
        ),
    )


class StyledPasswordChangeForm(PasswordChangeForm):
    """PasswordChangeForm with design-system widget classes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input input-bordered w-full"


class ProfileForm(forms.ModelForm):
    """Let a user edit their photo, language and theme (FR-AUTH-07)."""

    class Meta:
        model = User
        fields = ["photo", "language", "theme"]
        widgets = {
            "photo": forms.ClearableFileInput(
                attrs={
                    "accept": "image/jpeg,image/png,image/webp",
                    "class": "file-input file-input-bordered w-full",
                }
            ),
            "language": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "theme": forms.Select(attrs={"class": "select select-bordered w-full"}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        limit_kb = get_settings().max_photo_kb
        if photo and getattr(photo, "size", 0) > limit_kb * 1024:
            raise forms.ValidationError(
                _("Image must be %(kb)s KB or smaller.") % {"kb": limit_kb}
            )
        return photo


class RoleForm(forms.ModelForm):
    """Role name, description and permission assignment (FR-RBAC-02)."""

    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.order_by("module", "code"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Role
        fields = ["name", "description", "permissions"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "description": forms.Textarea(
                attrs={"rows": 3, "class": "textarea textarea-bordered w-full"}
            ),
        }


class UserForm(forms.ModelForm):
    """Create/edit a user account; one role per user (FR-AUTH-08)."""

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "personnel",
            "language",
            "theme",
            "is_active",
        ]
        widgets = {
            "username": forms.TextInput(
                attrs={"class": "input input-bordered w-full", "autocomplete": "off"}
            ),
            "first_name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "last_name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "email": forms.EmailInput(attrs={"class": "input input-bordered w-full"}),
            "role": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "personnel": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "language": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "theme": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].queryset = Role.objects.order_by("name")
        self.fields["personnel"].queryset = Personnel.objects.order_by("name")


class UserCreateForm(UserForm):
    password = forms.CharField(
        label=_("Temporary password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "input input-bordered w-full", "autocomplete": "new-password"}
        ),
    )


class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(
        label=_("New temporary password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "input input-bordered w-full", "autocomplete": "new-password"}
        ),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_new_password(self):
        value = self.cleaned_data["new_password"]
        validate_password(value, user=self.user)
        return value

