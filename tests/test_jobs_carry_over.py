"""Edge-case tests for P4-T09..T16: time boundaries, carry-over, Pending, search, Excel."""
from datetime import date, datetime, time
from io import BytesIO
from zoneinfo import ZoneInfo

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.urls import reverse
from openpyxl import load_workbook

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.core.time import active_shifts, operational_date
from apps.importer.models import ImportBatch
from apps.jobs.carry_over import (
    compute_completion_percent,
    reactivate_pending_job,
    run_carry_over,
    search_jobs,
    update_handover_note,
)
from apps.jobs.excel import generate_job_template, import_jobs_xlsx
from apps.jobs.models import Job, JobCarryOver, JobMaterial, JobTool
from apps.jobs.services import create_job, transition_job_status
from apps.master.models import Equipment, FunctionalLocation, Material, Personnel, Shift, Tool

pytestmark = pytest.mark.django_db
JKT = ZoneInfo("Asia/Jakarta")


def _make_user(username: str, *perm_codes: str) -> User:
    role = Role.objects.create(code=f"role-{username}", name=f"Role-{username}")
    for code in perm_codes:
        perm, _ = Permission.objects.get_or_create(
            code=code, defaults={"name": code, "module": code.split(".")[0]}
        )
        role.permissions.add(perm)
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="TestPassword123!",
        role=role,
    )


def _seed_shifts_and_masters():
    s1 = Shift.objects.create(
        code="S1", name="Shift 1", start_time=time(6, 0), end_time=time(15, 0), order=1
    )
    s2 = Shift.objects.create(
        code="S2", name="Shift 2", start_time=time(14, 0), end_time=time(23, 0), order=2
    )
    s3 = Shift.objects.create(
        code="S3",
        name="Shift 3",
        start_time=time(22, 0),
        end_time=time(7, 0),
        spans_midnight=True,
        order=3,
    )
    p1 = Personnel.objects.create(code="P001", name="Tono", is_active=True)
    p2 = Personnel.objects.create(code="P002", name="Sari", is_active=True)
    eq = Equipment.objects.create(code="EQ-1", name="Pump")
    floc = FunctionalLocation.objects.create(code="FL-1", name="Depot")
    mat = Material.objects.create(code="MAT-1", name="Oil", unit="L")
    tool = Tool.objects.create(code="TL-1", name="Meter", unit="pcs")
    return s1, s2, s3, p1, p2, eq, floc, mat, tool


@pytest.mark.parametrize(
    ("hour", "minute", "expected_day", "expected_shifts"),
    [
        (5, 59, date(2027, 2, 1), ["S3"]),
        (6, 0, date(2027, 2, 2), ["S1", "S3"]),
        (6, 59, date(2027, 2, 2), ["S1", "S3"]),
        (7, 0, date(2027, 2, 2), ["S1"]),
        (14, 0, date(2027, 2, 2), ["S1", "S2"]),
        (15, 0, date(2027, 2, 2), ["S2"]),
        (22, 0, date(2027, 2, 2), ["S2", "S3"]),
        (22, 59, date(2027, 2, 2), ["S2", "S3"]),
        (23, 0, date(2027, 2, 2), ["S3"]),
        (23, 59, date(2027, 2, 2), ["S3"]),
        (0, 0, date(2027, 2, 1), ["S3"]),
    ],
)
def test_time_boundary_minutes(hour, minute, expected_day, expected_shifts):
    _seed_shifts_and_masters()
    dt = datetime(2027, 2, 2, hour, minute, tzinfo=JKT)
    assert operational_date(dt) == expected_day
    codes = sorted(shift.code for shift in active_shifts(dt))
    assert codes == expected_shifts


class TestCarryOverAndKPIs:
    def test_carry_over_all_transitions_and_idempotency(self):
        s1, s2, s3, p1, *_ = _seed_shifts_and_masters()
        actor = _make_user("co_actor", "job.create", "job.status_update", "job.cancel_pending")
        day = date(2027, 2, 1)

        j_belum, _ = create_job(title="Belum", work_date=day, shift=s1, assignees=[p1], actor=actor)
        j_sedang, _ = create_job(
            title="Sedang", work_date=day, shift=s1, assignees=[p1], actor=actor
        )
        transition_job_status(j_sedang, Job.Status.SEDANG, actor)

        j_done, _ = create_job(title="Done", work_date=day, shift=s1, assignees=[p1], actor=actor)
        transition_job_status(j_done, Job.Status.SELESAI, actor)

        j_pend, _ = create_job(
            title="Pending", work_date=day, shift=s1, assignees=[p1], actor=actor
        )
        transition_job_status(j_pend, Job.Status.PENDING, actor, reason="Parts")

        j_batal, _ = create_job(title="Batal", work_date=day, shift=s1, assignees=[p1], actor=actor)
        transition_job_status(j_batal, Job.Status.BATAL, actor, reason="Cancelled")

        # Dry run moves nothing
        dry = run_carry_over(day, s1, dry_run=True)
        assert dry == {"moved": 0, "skipped": 0, "would_move": 2}
        j_belum.refresh_from_db()
        assert j_belum.shift == s1

        # Real run S1 -> S2
        stats1 = run_carry_over(day, s1, actor=actor)
        assert stats1 == {"moved": 2, "skipped": 0, "would_move": 0}
        for job in (j_belum, j_sedang):
            job.refresh_from_db()
            assert job.shift == s2
            assert job.work_date == day
            assert job.carry_count == 1
        for job in (j_done, j_pend, j_batal):
            job.refresh_from_db()
            assert job.shift == s1
            assert job.carry_count == 0

        # Idempotent second run on S1
        stats1_again = run_carry_over(day, s1, actor=actor)
        assert stats1_again["moved"] == 0

        # S2 -> S3 -> S1 next operational day
        run_carry_over(day, s2, actor=actor)
        run_carry_over(day, s3, actor=actor)
        j_belum.refresh_from_db()
        assert j_belum.shift == s1
        assert j_belum.work_date == date(2027, 2, 2)
        assert j_belum.carry_count == 3
        carry_logs = AuditLog.objects.filter(
            action="job.carry_over", entity_id=str(j_belum.pk)
        )
        assert carry_logs.count() == 3

        # Handover note update
        carry = JobCarryOver.objects.filter(job=j_belum).first()
        update_handover_note(carry, "Checked valves", actor)
        carry.refresh_from_db()
        assert carry.manual_note == "Checked valves"

    def test_carry_over_management_command(self):
        s1, s2, _s3, p1, *_ = _seed_shifts_and_masters()
        actor = _make_user("cmd_actor", "job.create")
        job, _ = create_job(
            title="Cmd Job", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        call_command("carry_over", "--shift", "S1", "--date", "2027-02-01", "--dry-run")
        job.refresh_from_db()
        assert job.shift == s1

        call_command("carry_over", "--shift", "S1", "--date", "2027-02-01")
        job.refresh_from_db()
        assert job.shift == s2

    def test_completion_percent_formula(self):
        s1, _s2, _s3, p1, *_ = _seed_shifts_and_masters()
        actor = _make_user("kpi_actor", "job.create", "job.status_update", "job.cancel_pending")
        assert compute_completion_percent([]) is None

        day = date(2027, 2, 1)
        j1, _ = create_job(title="1", work_date=day, shift=s1, assignees=[p1], actor=actor)
        j2, _ = create_job(title="2", work_date=day, shift=s1, assignees=[p1], actor=actor)
        j3, _ = create_job(title="3", work_date=day, shift=s1, assignees=[p1], actor=actor)
        j4, _ = create_job(title="4", work_date=day, shift=s1, assignees=[p1], actor=actor)
        transition_job_status(j1, Job.Status.SELESAI, actor)
        transition_job_status(j2, Job.Status.PENDING, actor, reason="Wait")
        transition_job_status(j3, Job.Status.BATAL, actor, reason="Drop")
        for job in (j1, j2, j3, j4):
            job.refresh_from_db()
        # Selesai=1, Pending=1, Belum=1, Batal=1 -> 1 / (4 - 1) = 33.3%
        assert compute_completion_percent([j1, j2, j3, j4]) == 33.3


class TestPendingSearchImportViews:
    def test_pending_reactivation_and_batal_reopen(self, client):
        s1, s2, _s3, p1, *_ = _seed_shifts_and_masters()
        admin = _make_user(
            "pend_admin",
            "job.view",
            "job.create",
            "job.status_update",
            "job.cancel_pending",
            "job.reopen",
        )
        job, _ = create_job(
            title="Pending Item", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=admin
        )
        transition_job_status(job, Job.Status.PENDING, admin, reason="No tool")

        client.force_login(admin)
        res = client.get(reverse("job_pending_backlog"))
        assert res.status_code == 200
        assert "Pending Item" in res.content.decode()

        reactivate_pending_job(job, date(2027, 2, 3), s2, admin, note="Tool arrived")
        job.refresh_from_db()
        assert job.status == Job.Status.BELUM
        assert job.work_date == date(2027, 2, 3)
        assert job.shift == s2

        with pytest.raises(ValidationError):
            reactivate_pending_job(job, date(2027, 2, 4), s1, admin)

        # Batal -> Belum re-open via view
        transition_job_status(job, Job.Status.BATAL, admin, reason="Mistake")
        reopen_res = client.post(
            reverse("job_status_update", args=[job.pk]),
            {"to_status": "BELUM", "reason": "Confirmed needed"},
        )
        assert reopen_res.status_code == 302
        job.refresh_from_db()
        assert job.status == Job.Status.BELUM

    def test_search_jobs_filters(self, client):
        s1, s2, _s3, p1, p2, eq, floc, *_ = _seed_shifts_and_masters()
        user = _make_user("srch_user", "job.view", "job.create")
        create_job(
            title="Pump Repair",
            work_date=date(2027, 2, 1),
            shift=s1,
            equipment=eq,
            functional_location=floc,
            assignees=[p1],
            actor=user,
        )
        create_job(
            title="Door Check",
            work_date=date(2027, 2, 2),
            shift=s2,
            assignees=[p2],
            actor=user,
        )
        assert len(search_jobs({"q": "Pump"})) == 1
        assert len(search_jobs({"shift": "S2"})) == 1
        assert len(search_jobs({"equipment": eq.pk})) == 1
        assert len(search_jobs({"floc": floc.pk})) == 1
        assert len(search_jobs({"personnel": p2.pk})) == 1

        client.force_login(user)
        assert client.get(f"{reverse('job_search')}?q=Pump").status_code == 200

    def test_job_excel_import_3_sheets_and_atomic_rollback(self):
        _seed_shifts_and_masters()
        actor = _make_user("jimp_actor", "job.import")

        stream = generate_job_template()
        wb = load_workbook(stream)
        for name in ("job", "job_material", "job_tool"):
            ws = wb[name]
            if ws.max_row >= 2:
                ws.delete_rows(2, ws.max_row - 1)
        wb["job"].append(
            ["J1", "", "Imported Pump Job", "Desc", "2027-02-01", "S1", "EQ-1", "FL-1", "P001;P002"]
        )
        wb["job_material"].append(["J1", "MAT-1", "3"])
        wb["job_tool"].append(["J1", "TL-1", "2"])

        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)
        buf.name = "jobs-valid.xlsx"

        result, batch = import_jobs_xlsx(buf, actor)
        assert result.ok is True
        assert batch.status == ImportBatch.Status.SUCCESS
        assert Job.objects.count() == 1
        assert JobMaterial.objects.count() == 1
        assert JobTool.objects.count() == 1

        # Now test atomic rejection when job_material references unknown job_ref
        bad_wb = load_workbook(generate_job_template())
        for name in ("job", "job_material", "job_tool"):
            ws = bad_wb[name]
            if ws.max_row >= 2:
                ws.delete_rows(2, ws.max_row - 1)
        bad_wb["job"].append(
            ["J2", "", "Should Rollback", "", "2027-02-01", "S1", "", "", "P001"]
        )
        bad_wb["job_material"].append(["NO_REF", "MAT-1", "0"])

        bad_buf = BytesIO()
        bad_wb.save(bad_buf)
        bad_buf.seek(0)
        bad_buf.name = "jobs-bad.xlsx"

        bad_res, bad_batch = import_jobs_xlsx(bad_buf, actor)
        assert bad_res.ok is False
        assert bad_batch.status == ImportBatch.Status.FAILED
        assert Job.objects.count() == 1  # J2 was NOT saved!
