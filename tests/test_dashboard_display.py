"""Tests for room display 1920x1080 views and template (P5-T02, FR-DB-01, BR-15)."""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.core.models import SystemSetting
from apps.dashboard.services import dashboard_snapshot as real_dashboard_snapshot
from apps.jobs.models import Job
from apps.master.models import Personnel, Shift
from apps.roster.models import RosterEntry

pytestmark = pytest.mark.django_db
JKT = ZoneInfo("Asia/Jakarta")


def _user(username="display", *, with_monitor=False):
    role = None
    if with_monitor:
        role = Role.objects.create(code=f"role-{username}", name=f"Role {username}")
        perm, _ = Permission.objects.get_or_create(
            code="dashboard.monitor",
            defaults={"name": "View supervisor dashboard", "module": "dashboard"},
        )
        role.permissions.add(perm)
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="TestPassword123!",
        role=role,
    )


def _shift(code="S1", order=1, start=time(6, 0), end=time(15, 0), spans=False):
    return Shift.objects.create(
        code=code,
        name=f"Shift {code}",
        start_time=start,
        end_time=end,
        spans_midnight=spans,
        order=order,
    )


def _freeze_display_now(monkeypatch, fixed_now):
    def fake_snapshot(*, target_date=None, shift_code=None, now=None):
        return real_dashboard_snapshot(
            target_date=target_date, shift_code=shift_code, now=fixed_now
        )

    monkeypatch.setattr("apps.dashboard.views.dashboard_snapshot", fake_snapshot)


def test_room_display_requires_permission(client):
    user = _user(with_monitor=False)
    client.force_login(user)
    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 403
    resp_partial = client.get(reverse("dashboard_display_partial"))
    assert resp_partial.status_code == 403


def test_room_display_renders_dark_offline_layout(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    s1 = _shift()
    day = date(2027, 2, 1)
    p = Personnel.objects.create(code="P1", name="Budi Santoso", is_active=True)
    RosterEntry.objects.create(personnel=p, date=day, shift=RosterEntry.ShiftCode.S1)
    Job.objects.create(
        number="J-101",
        title="Inspect Substation Breaker",
        work_date=day,
        shift=s1,
        status=Job.Status.SEDANG,
        carry_count=1,
    )

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'data-theme="holly"' in html
    assert 'data-display-mode="room"' in html
    assert "Budi Santoso" in html
    assert "Inspect Substation Breaker" in html
    assert "J-101" in html
    assert "Terbawa" in html
    assert "Not Started" in html
    assert "In Progress" in html
    assert "Completed" in html
    assert "http://" not in html
    assert "https://" not in html


def test_room_display_shows_both_shifts_during_overlap(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    _shift("S1", 1, time(6, 0), time(15, 0))
    _shift("S2", 2, time(14, 0), time(23, 0))
    day = date(2027, 2, 1)
    p1 = Personnel.objects.create(code="P1", name="Andi", is_active=True)
    p2 = Personnel.objects.create(code="P2", name="Citra", is_active=True)
    RosterEntry.objects.create(personnel=p1, date=day, shift=RosterEntry.ShiftCode.S1)
    RosterEntry.objects.create(personnel=p2, date=day, shift=RosterEntry.ShiftCode.S2)

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 14, 30, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert "S1" in html and "S2" in html
    assert "Andi" in html and "Citra" in html


def test_room_display_omits_private_reason_details(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    s1 = _shift()
    day = date(2027, 2, 1)
    Job.objects.create(
        number="J-202",
        title="Cable Inspection",
        work_date=day,
        shift=s1,
        status=Job.Status.PENDING,
        description="SECRET_REASON_PHONE_08123456789",
    )

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert "Cable Inspection" in html
    assert "SECRET_REASON_PHONE_08123456789" not in html
    assert "data:image/" not in html


def test_room_display_respects_light_display_mode(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    setting = SystemSetting.load()
    setting.display_mode = SystemSetting.DisplayMode.LIGHT
    setting.save()

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    assert 'data-theme="holly-light"' in resp.content.decode()


def test_room_display_partial_returns_body_fragment(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    _shift()

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display_partial"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'id="rd-body"' in html
    assert 'data-updated-at="09:00:00"' in html
    assert "<!DOCTYPE html>" not in html
    assert "No personnel assigned." in html


def test_room_display_wires_sse_polling_and_stale_banner(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    setting = SystemSetting.load()
    setting.dashboard_refresh_seconds = 20
    setting.save()

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'data-refresh-seconds="20"' in html
    assert f'data-partial-url="{reverse("dashboard_display_partial")}"' in html
    assert f'data-stream-url="{reverse("dashboard_stream")}"' in html
    assert 'id="rd-stale-banner"' in html
    assert 'id="rd-last-updated"' in html
    assert 'id="rd-status-dot"' in html
    assert "new EventSource" in html


def test_room_display_wires_auto_paging(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    _shift()

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'data-auto-page-seconds="10"' in html
    assert "setupAutoPaging" in html
    assert "rd-page-indicator" in html
    assert "rd:updated" in html
