"""Tests for personal 'My Schedule' view (P3-T07, FR-RO-06)."""
from datetime import date, time

import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.master.models import Personnel, Shift
from apps.roster.models import RosterEntry

pytestmark = pytest.mark.django_db


def test_my_schedule_requires_login(client):
    res = client.get(reverse("roster_my_schedule"))
    assert res.status_code == 302


def test_my_schedule_unlinked_user_shows_empty_state(client):
    user = User.objects.create_user(
        username="unlinked",
        email="unlinked@example.com",
        password="TestPassword123!",
    )
    client.force_login(user)
    res = client.get(reverse("roster_my_schedule"))
    assert res.status_code == 200
    assert "not linked to a personnel record" in res.content.decode()


def test_my_schedule_shows_personnel_shifts_and_hours(client):
    Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        spans_midnight=False,
        order=1,
    )
    person = Personnel.objects.create(code="P900", name="Rina", is_active=True)
    user = User.objects.create_user(
        username="rina",
        email="rina@example.com",
        password="TestPassword123!",
        personnel=person,
    )
    RosterEntry.objects.create(personnel=person, date=date(2027, 1, 11), shift="S1")

    client.force_login(user)
    res = client.get(f"{reverse('roster_my_schedule')}?week=2027-01-13")
    assert res.status_code == 200
    html = res.content.decode()
    assert "Rina" in html
    assert "S1" in html
    assert "06:00" in html
    assert "15:00" in html
    assert "OFF" in html
