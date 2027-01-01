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
    assert 'data-shift-card="S1"' in html
    assert 'data-shift-card="S2"' in html
    assert html.count('data-shift-active="true"') == 2


def test_room_display_shows_all_shifts_and_highlights_only_active_shift(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    s1 = _shift("S1", 1, time(6, 0), time(15, 0))
    s2 = _shift("S2", 2, time(14, 0), time(23, 0))
    s3 = _shift("S3", 3, time(22, 0), time(7, 0), spans=True)
    day = date(2027, 2, 1)

    p1 = Personnel.objects.create(code="P1", name="Andi Pagi", is_active=True)
    p2 = Personnel.objects.create(code="P2", name="Budi Sore", is_active=True)
    p3 = Personnel.objects.create(code="P3", name="Citra Malam", is_active=True)
    RosterEntry.objects.create(personnel=p1, date=day, shift=RosterEntry.ShiftCode.S1)
    RosterEntry.objects.create(personnel=p2, date=day, shift=RosterEntry.ShiftCode.S2)
    RosterEntry.objects.create(personnel=p3, date=day, shift=RosterEntry.ShiftCode.S3)

    Job.objects.create(number="J-S1", title="Morning Task", work_date=day, shift=s1)
    Job.objects.create(number="J-S2", title="Afternoon Task", work_date=day, shift=s2)
    Job.objects.create(number="J-S3", title="Night Task", work_date=day, shift=s3)

    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    # All shifts' rosters and jobs appear
    assert "Andi Pagi" in html and "Budi Sore" in html and "Citra Malam" in html
    assert "Morning Task" in html and "Afternoon Task" in html and "Night Task" in html
    # Only S1 is active at 09:00; S2 and S3 are inactive/standby
    assert 'data-shift-card="S1"' in html
    assert 'data-shift-card="S2"' in html
    assert 'data-shift-card="S3"' in html
    assert html.count('data-shift-active="true"') == 1
    assert html.count('data-shift-active="false"') == 2
    assert "ACTIVE NOW" in html
    assert "STANDBY" in html
    assert "rd-accent-s1" in html and "rd-accent-s2" in html and "rd-accent-s3" in html
    assert 'data-active-count="1"' in html
    # Top KPI strip is hidden on room display
    assert "Material &amp; tools" not in html
    assert "Needs action" not in html


def test_room_display_handles_three_active_shifts_and_silent_refresh(client, monkeypatch):
    user = _user(with_monitor=True)
    client.force_login(user)
    _shift("S1", 1, time(6, 0), time(15, 0))
    _shift("S2", 2, time(14, 0), time(23, 0))
    _shift("S3", 3, time(22, 0), time(7, 0), spans=True)
    _shift("OH", 4, time(8, 0), time(17, 0))

    # At 14:30 S1, S2, and OH are all active; only S3 is standby.
    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 14, 30, tzinfo=JKT))

    resp = client.get(reverse("dashboard_display"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'data-active-count="3"' in html
    assert 'data-total-count="4"' in html
    assert html.count('data-shift-active="true"') == 3
    assert html.count('data-shift-active="false"') == 1
    assert "patchDashboardHtml" in html
    assert "buildRosterPages" in html
    assert "savedJobPages" in html
    assert "savedRosterPages" in html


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


def test_public_display_login_mode_blocks_anonymous(client):
    setting = SystemSetting.load()
    setting.display_access_mode = SystemSetting.DisplayAccessMode.LOGIN
    setting.save()

    assert client.get(reverse("public_display")).status_code == 302
    assert client.get(reverse("public_summary_api")).status_code == 302


def test_public_display_token_mode_and_rotation(client):
    from apps.dashboard.services import revoke_display_token, rotate_display_token

    setting = SystemSetting.load()
    setting.display_access_mode = SystemSetting.DisplayAccessMode.PUBLIC
    setting.display_frame_ancestors = "https://zabbix.internal"
    setting.save()
    token = rotate_display_token()

    # Missing or wrong token rejected.
    assert client.get(reverse("public_display")).status_code == 403
    assert client.get(f"{reverse('public_display')}?token=wrong").status_code == 403
    assert client.get(reverse("public_summary_api")).status_code == 403

    # Valid token allowed with CSP frame-ancestors header and polling-only mode.
    resp = client.get(f"{reverse('public_display')}?token={token}")
    assert resp.status_code == 200
    html = resp.content.decode()
    assert f"?token={token}" in html
    assert "data-stream-url=" not in html
    assert "frame-ancestors 'self' https://zabbix.internal" in resp["Content-Security-Policy"]

    # Rotate invalidates old token.
    new_token = rotate_display_token()
    assert new_token != token
    assert client.get(f"{reverse('public_display')}?token={token}").status_code == 403
    assert client.get(f"{reverse('public_display')}?token={new_token}").status_code == 200

    # Revoke clears token.
    revoke_display_token()
    assert client.get(reverse("public_display")).status_code == 200


def test_public_summary_api_returns_minimal_json(client):
    setting = SystemSetting.load()
    setting.display_access_mode = SystemSetting.DisplayAccessMode.PUBLIC
    setting.display_token = ""
    setting.save()
    s1 = _shift()
    day = date(2027, 2, 1)
    Personnel.objects.create(code="P9", name="Rahasia Personel", is_active=True)
    Job.objects.create(
        number="J-900",
        title="Private Job Title",
        description="Private desc",
        work_date=day,
        shift=s1,
        status=Job.Status.SELESAI,
    )

    resp = client.get(reverse("public_summary_api"))
    assert resp.status_code == 200
    data = resp.json()
    assert "completion_pct" in data
    assert "status_counts" in data
    assert "updated_at" in data
    raw = resp.content.decode()
    assert "Rahasia Personel" not in raw
    assert "Private desc" not in raw


def test_supervisor_filter_lists_all_shifts_and_drill_down_works(client, monkeypatch):
    user = _user(username="sup", with_monitor=True)
    view_perm, _ = Permission.objects.get_or_create(
        code="job.view", defaults={"name": "View jobs", "module": "jobs"}
    )
    user.role.permissions.add(view_perm)
    client.force_login(user)

    s1 = _shift("S1", 1, time(6, 0), time(15, 0))
    _shift("S2", 2, time(14, 0), time(23, 0))
    _shift("S3", 3, time(22, 0), time(7, 0), spans=True)
    day = date(2027, 2, 1)
    job = Job.objects.create(number="J-301", title="Drill Target", work_date=day, shift=s1)
    _freeze_display_now(monkeypatch, datetime(2027, 2, 1, 9, 0, tzinfo=JKT))

    resp = client.get(f"{reverse('dashboard_supervisor')}?date={day.isoformat()}")
    assert resp.status_code == 200
    html = resp.content.decode()
    assert "S1" in html and "S2" in html and "S3" in html
    assert reverse("job_detail", args=[job.pk]) in html

    detail_resp = client.get(reverse("job_detail", args=[job.pk]))
    assert detail_resp.status_code == 200
    assert "Drill Target" in detail_resp.content.decode()


def test_dashboard_snapshot_query_count_bounded_no_n_plus_one(django_assert_num_queries):
    s1 = _shift("S1", 1, time(6, 0), time(15, 0))
    day = date(2027, 2, 1)
    for i in range(15):
        p = Personnel.objects.create(code=f"P{i:02d}", name=f"Tech {i}", is_active=True)
        RosterEntry.objects.create(personnel=p, date=day, shift=RosterEntry.ShiftCode.S1)
        Job.objects.create(
            number=f"J-{i:03d}", title=f"Job {i}", work_date=day, shift=s1
        )

    now = datetime(2027, 2, 1, 9, 0, tzinfo=JKT)
    # Fixed small query budget regardless of 15 jobs/personnel (no N+1).
    with django_assert_num_queries(8):
        snap = real_dashboard_snapshot(target_date=day, now=now)
    assert snap["total_jobs"] == 15


def test_public_summary_50_requests_under_300ms_avg(client):
    import time as time_mod

    setting = SystemSetting.load()
    setting.display_access_mode = SystemSetting.DisplayAccessMode.PUBLIC
    setting.display_token = ""
    setting.save()
    _shift()

    url = reverse("public_summary_api")
    start = time_mod.perf_counter()
    for _ in range(50):
        assert client.get(url).status_code == 200
    elapsed_ms = (time_mod.perf_counter() - start) * 1000
    assert (elapsed_ms / 50) < 300
