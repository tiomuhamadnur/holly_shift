"""Tests for the shift master and seed command (P2-T03)."""
from datetime import time

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Shift


def make_role(code, *permission_codes):
    role = Role.objects.create(code=code, name=code.title())
    for permission_code in permission_codes:
        permission, _ = Permission.objects.get_or_create(
            code=permission_code, defaults={"name": permission_code}
        )
        role.permissions.add(permission)
    return role


@pytest.fixture
def viewer(db):
    return User.objects.create_user(
        username="shift-viewer",
        password="S3cretPass!",
        role=make_role("shift-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="shift-manager",
        password="S3cretPass!",
        role=make_role("shift-manager", "master.view", "master.manage"),
    )


def make_shift(**kwargs):
    defaults = {
        "code": "S1",
        "name": "Shift 1",
        "start_time": time(6, 0),
        "end_time": time(15, 0),
        "order": 1,
    }
    defaults.update(kwargs)
    return Shift.objects.create(**defaults)


@pytest.mark.django_db
def test_seed_creates_four_shifts():
    call_command("seed_shifts", verbosity=0)

    assert Shift.objects.count() == 4
    shift_3 = Shift.objects.get(code="S3")
    assert shift_3.start_time == time(22, 0)
    assert shift_3.end_time == time(7, 0)
    assert shift_3.spans_midnight is True
    office_hour = Shift.objects.get(code="OH")
    assert office_hour.name == "Office Hour"
    assert office_hour.start_time == time(8, 0)
    assert office_hour.end_time == time(17, 0)
    assert office_hour.spans_midnight is False


@pytest.mark.django_db
def test_seed_is_idempotent_and_preserves_edits():
    call_command("seed_shifts", verbosity=0)
    shift = Shift.objects.get(code="S1")
    shift.start_time = time(7, 0)
    shift.save()

    call_command("seed_shifts", verbosity=0)

    assert Shift.objects.count() == 4
    shift.refresh_from_db()
    assert shift.start_time == time(7, 0)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("shift_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-shift", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("shift_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_shows_shifts(client, viewer):
    make_shift(code="S1", name="Shift 1")
    client.force_login(viewer)

    response = client.get(reverse("shift_list"))

    assert response.status_code == 200
    assert b"S1" in response.content
    assert b"Shift 1" in response.content


@pytest.mark.django_db
def test_search_matches_code(client, viewer):
    make_shift(code="S1", name="Shift 1", order=1)
    make_shift(code="S2", name="Shift 2", order=2)
    client.force_login(viewer)

    response = client.get(reverse("shift_list"), {"q": "s2"})

    codes = [shift.code for shift in response.context["shift_list"]]
    assert codes == ["S2"]


@pytest.mark.django_db
def test_update_shift_and_audit(client, manager):
    shift = make_shift()
    client.force_login(manager)

    response = client.post(
        reverse("shift_update", args=[shift.pk]),
        {
            "code": "S1",
            "name": "Pagi",
            "start_time": "06:00",
            "end_time": "14:00",
            "order": 1,
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    shift.refresh_from_db()
    assert shift.name == "Pagi"
    assert shift.end_time == time(14, 0)
    log = AuditLog.objects.get(
        entity="Shift", entity_id=str(shift.pk), action=AuditLog.Action.UPDATE
    )
    assert log.before["end_time"] == "15:00:00"
    assert log.after["end_time"] == "14:00:00"


@pytest.mark.django_db
def test_update_denied_without_manage_permission(client, viewer):
    shift = make_shift()
    client.force_login(viewer)

    response = client.get(reverse("shift_update", args=[shift.pk]))

    assert response.status_code == 403


@pytest.mark.django_db
def test_update_rejects_non_spanning_shift_that_ends_before_start(client, manager):
    shift = make_shift()
    client.force_login(manager)

    response = client.post(
        reverse("shift_update", args=[shift.pk]),
        {
            "code": "S1",
            "name": "Shift 1",
            "start_time": "15:00",
            "end_time": "06:00",
            "order": 1,
            "is_active": "on",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors["end_time"]
    shift.refresh_from_db()
    assert shift.start_time == time(6, 0)
