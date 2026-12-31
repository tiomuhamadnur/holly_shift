"""Tests for dashboard aggregation service and endpoints (P5-T01)."""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.dashboard.services import dashboard_snapshot, publish_dashboard_event
from apps.jobs.models import Job
from apps.master.models import Personnel, Shift
from apps.roster.models import RosterEntry

pytestmark = pytest.mark.django_db
JKT = ZoneInfo("Asia/Jakarta")


def _user(username="dash", *, with_monitor=False):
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


def _job(number, shift, work_date, **extra):
    defaults = {"title": f"Job {number}", "work_date": work_date, "shift": shift}
    defaults.update(extra)
    return Job.objects.create(number=number, **defaults)


def test_snapshot_counts_completion_carried_and_readiness():
    s1 = _shift()
    day = date(2027, 2, 1)
    _job("J-001", s1, day, status=Job.Status.SELESAI)
    _job("J-002", s1, day, status=Job.Status.SEDANG, carry_count=1)
    _job("J-003", s1, day, status=Job.Status.BELUM)
    _job("J-004", s1, day, status=Job.Status.PENDING)
    _job("J-005", s1, day, status=Job.Status.BATAL)

    now = datetime(2027, 2, 1, 8, 0, tzinfo=JKT)
    snap = dashboard_snapshot(target_date=day, now=now)

    assert snap["total_jobs"] == 5
    assert snap["status_counts"]["SELESAI"] == 1
    assert snap["status_counts"]["PENDING"] == 1
    assert snap["carried_count"] == 1
    # BR-07: Selesai / (all - Batal) = 1 / 4 = 25.0
    assert snap["completion_pct"] == 25.0
    assert snap["readiness_pct"] is None


def test_snapshot_empty_scope_completion_none():
    _shift()
    now = datetime(2027, 2, 2, 8, 0, tzinfo=JKT)
    snap = dashboard_snapshot(target_date=date(2027, 2, 2), now=now)
    assert snap["total_jobs"] == 0
    assert snap["completion_pct"] is None


def test_snapshot_includes_personnel_for_active_shift():
    _shift()
    p = Personnel.objects.create(code="P1", name="Andi", is_active=True)
    RosterEntry.objects.create(personnel=p, date=date(2027, 2, 1), shift=RosterEntry.ShiftCode.S1)

    now = datetime(2027, 2, 1, 10, 0, tzinfo=JKT)
    snap = dashboard_snapshot(target_date=date(2027, 2, 1), now=now)

    panel = next(x for x in snap["shift_panels"] if x["shift"].code == "S1")
    assert panel["personnel"][0]["name"] == "Andi"


def test_publish_dashboard_event_noop_without_redis(monkeypatch):
    monkeypatch.setattr("apps.dashboard.services._redis_client", lambda: None)
    publish_dashboard_event("job.updated", {"id": 1})  # should not raise


def test_supervisor_dashboard_requires_login(client):
    response = client.get(reverse("dashboard_supervisor"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_supervisor_dashboard_requires_permission(client):
    user = _user("noperm")
    client.force_login(user)
    response = client.get(reverse("dashboard_supervisor"))
    assert response.status_code == 403


def test_supervisor_dashboard_renders(client):
    _shift()
    user = _user("viewer", with_monitor=True)
    client.force_login(user)
    response = client.get(reverse("dashboard_supervisor"), {"date": "2027-02-01"})
    assert response.status_code == 200
    assert b"Supervisor Dashboard" in response.content


def test_dashboard_summary_api(client):
    s1 = _shift()
    _job("J-010", s1, date(2027, 2, 1), status=Job.Status.SELESAI)
    user = _user("apiuser", with_monitor=True)
    client.force_login(user)
    response = client.get(reverse("dashboard_summary_api"), {"date": "2027-02-01"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_jobs"] == 1
    assert data["status_counts"]["SELESAI"] == 1
