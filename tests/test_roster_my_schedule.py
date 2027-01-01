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


def test_my_schedule_calendar_modes_show_shift_and_assigned_jobs(client):
    from apps.jobs.models import Job, JobAssignee

    s1 = Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        order=1,
    )
    person = Personnel.objects.create(code="P-CAL", name="Budi Cal", type=Personnel.Type.ORGANIK)
    other = Personnel.objects.create(code="P-OTH", name="Other Person", type=Personnel.Type.TAD)
    user = User.objects.create_user(
        username="budi_cal",
        password="Password123!",
        personnel=person,
    )
    work_date = date(2027, 1, 13)
    RosterEntry.objects.create(personnel=person, date=work_date, shift="S1")

    my_job = Job.objects.create(
        number="JOB-20270113-001",
        title="Inspeksi Eskalator Harian",
        work_date=work_date,
        shift=s1,
    )
    JobAssignee.objects.create(job=my_job, personnel=person)

    other_job = Job.objects.create(
        number="JOB-20270113-002",
        title="Pekerjaan Orang Lain",
        work_date=work_date,
        shift=s1,
    )
    JobAssignee.objects.create(job=other_job, personnel=other)

    client.force_login(user)

    # Monthly view (default when no week/mode params)
    res_month = client.get(f"{reverse('roster_my_schedule')}?mode=month&date=2027-01-13")
    assert res_month.status_code == 200
    html_month = res_month.content.decode()
    assert "my-schedule-month-grid" in html_month
    assert "January 2027" in html_month or "Januari 2027" in html_month
    assert "Inspeksi Eskalator Harian" in html_month
    assert "Pekerjaan Orang Lain" not in html_month

    # Weekly view
    res_week = client.get(f"{reverse('roster_my_schedule')}?mode=week&date=2027-01-13")
    assert res_week.status_code == 200
    html_week = res_week.content.decode()
    assert "my-schedule-week-grid" in html_week
    assert "JOB-20270113-001" in html_week
    assert "Inspeksi Eskalator Harian" in html_week
    assert "Pekerjaan Orang Lain" not in html_week

    # Daily view
    res_day = client.get(f"{reverse('roster_my_schedule')}?mode=day&date=2027-01-13")
    assert res_day.status_code == 200
    html_day = res_day.content.decode()
    assert "Shift 1" in html_day
    assert "06:00" in html_day
    assert "JOB-20270113-001" in html_day
    assert "Inspeksi Eskalator Harian" in html_day
    assert "Pekerjaan Orang Lain" not in html_day
