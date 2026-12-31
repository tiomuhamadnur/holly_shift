"""Regression tests for the PO UI/UX revision (RUI Sprint A/B)."""
import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.jobs.models import Job

pytestmark = pytest.mark.django_db


def _user(username="uiuser"):
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="TestPassword123!",
        first_name="UI",
        last_name="User",
    )


def test_login_page_has_favicon_and_developer_footer(client):
    response = client.get(reverse("login"))
    content = response.content.decode()
    assert 'rel="icon" type="image/svg+xml"' in content
    assert "icons/favicon.svg" in content
    assert "Holly Shift" in content
    assert "Tio Muhamad Nur" in content
    assert "https://www.linkedin.com/in/tiomuhamadnur/" in content
    assert 'rel="noopener noreferrer"' in content


def test_authenticated_shell_has_clock_sidebar_dropdown_and_logout_modal(client):
    user = _user()
    client.force_login(user)
    response = client.get(reverse("home"))
    content = response.content.decode()

    assert response.status_code == 200
    assert "data-live-clock" in content
    assert "data-sidebar-toggle" in content
    assert "sidebar-scroll" in content
    assert "Open account menu" in content
    assert user.email in content
    assert 'id="language"' not in content  # anchor belongs to profile page, not home
    assert 'id="logout_modal"' in content
    assert "Confirm sign out" in content
    assert 'action="/accounts/logout/"' in content
    assert "js/ui.js" in content
    assert "css/ui.css" in content


def test_profile_language_anchor_and_signout_uses_modal(client):
    user = _user("profileui")
    client.force_login(user)
    response = client.get(reverse("profile"))
    content = response.content.decode()
    assert 'id="language"' in content
    assert "logout_modal.showModal()" in content


def test_job_status_labels_are_english_only():
    labels = dict(Job.Status.choices)
    assert labels[Job.Status.BELUM] == "Not Started"
    assert labels[Job.Status.SEDANG] == "In Progress"
    assert labels[Job.Status.SELESAI] == "Completed"
    assert labels[Job.Status.PENDING] == "Pending"
    assert labels[Job.Status.BATAL] == "Cancelled"
    assert "Belum" not in labels.values()
    assert "Sedang" not in labels.values()
    assert "Selesai" not in labels.values()
    assert "Batal" not in labels.values()
