"""Tests for the authenticated operational overview on home."""
from datetime import time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.core.time import operational_date
from apps.jobs.models import Job
from apps.master.models import Personnel, Shift

pytestmark = pytest.mark.django_db


def _user(username="viewer"):
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="TestPassword123!",
    )


def _shift():
    return Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        spans_midnight=False,
        order=1,
    )


def _job(number, shift, **extra):
    defaults = {
        "title": f"Job {number}",
        "work_date": operational_date(timezone.now()),
        "shift": shift,
    }
    defaults.update(extra)
    return Job.objects.create(number=number, **defaults)


def test_home_unauthenticated_has_no_job_context(client):
    response = client.get(reverse("home"))

    assert response.status_code == 200
    assert "today_jobs" not in response.context


def test_home_aggregates_todays_jobs(client):
    shift = _shift()
    _user("viewer1")
    client.login(username="viewer1", password="TestPassword123!")
    op_day = operational_date(timezone.now())

    _job("JOB-20270101-001", shift, work_date=op_day, status=Job.Status.SELESAI)
    _job("JOB-20270101-002", shift, work_date=op_day, status=Job.Status.SEDANG)
    _job("JOB-20270101-003", shift, work_date=op_day, status=Job.Status.BELUM, carry_count=2)
    _job("JOB-20270101-004", shift, work_date=op_day, status=Job.Status.BATAL)
    _job(
        "JOB-20270101-005",
        shift,
        work_date=op_day - timedelta(days=1),
        status=Job.Status.PENDING,
    )

    response = client.get(reverse("home"))

    assert response.status_code == 200
    ctx = response.context
    assert ctx["total_today"] == 4
    assert ctx["done_count"] == 1
    assert ctx["in_progress_count"] == 1
    assert ctx["carried_count"] == 1
    assert ctx["pending_count"] == 1
    assert ctx["completion_pct"] == pytest.approx(33.3)


def test_home_counts_only_active_personnel(client):
    shift = _shift()
    _user("viewer2")
    client.login(username="viewer2", password="TestPassword123!")
    Personnel.objects.create(code="P-ACT", name="Active", is_active=True)
    Personnel.objects.create(code="P-INACT", name="Inactive", is_active=False)

    response = client.get(reverse("home"))

    assert response.status_code == 200
    assert response.context["active_personnel_count"] == 1
