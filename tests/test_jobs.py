"""Tests for Phase 4 tasks P4-T01 through P4-T08 (jobs, checklists, status, photos)."""
import io
from datetime import date, time
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.jobs.models import Attachment, Job, JobMaterial, JobTool
from apps.jobs.services import (
    JobConflictError,
    add_job_material,
    add_job_tool,
    compute_readiness_percent,
    create_job,
    generate_job_number,
    toggle_material_ready,
    toggle_tool_ready,
    transition_job_status,
    update_job,
)
from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    JobTemplateMaterial,
    JobTemplateTool,
    Material,
    Personnel,
    Shift,
    Tool,
)
from apps.roster.models import RosterEntry

pytestmark = pytest.mark.django_db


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


def _make_png_bytes(width: int = 80, height: int = 60, color=(20, 120, 220)) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color)
    img.save(buf, format="PNG")
    return buf.getvalue()


def _seed_basics():
    s1 = Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        spans_midnight=False,
        order=1,
    )
    p1 = Personnel.objects.create(code="P001", name="Andi", is_active=True)
    p2 = Personnel.objects.create(code="P002", name="Bela", is_active=True)
    eq = Equipment.objects.create(code="EQ-1", name="Pump A")
    floc = FunctionalLocation.objects.create(code="FL-1", name="Station North")
    mat = Material.objects.create(code="MAT-1", name="Grease", unit="kg")
    tool = Tool.objects.create(code="TL-1", name="Wrench", unit="pcs")
    return s1, p1, p2, eq, floc, mat, tool


class TestJobServices:
    def test_generate_job_number_sequential_per_date(self):
        s1, p1, *_ = _seed_basics()
        actor = _make_user("num_actor", "job.create")
        assert generate_job_number(date(2027, 2, 1)) == "JOB-20270201-001"

        j1, _ = create_job(
            title="First", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        j2, _ = create_job(
            title="Second", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        j_other, _ = create_job(
            title="Other day", work_date=date(2027, 2, 2), shift=s1, assignees=[p1], actor=actor
        )
        assert j1.number == "JOB-20270201-001"
        assert j2.number == "JOB-20270201-002"
        assert j_other.number == "JOB-20270202-001"

    def test_create_job_prefills_template_and_warns_off_roster(self):
        s1, p1, p2, eq, floc, mat, tool = _seed_basics()
        actor = _make_user("tpl_actor", "job.create")
        RosterEntry.objects.create(personnel=p1, date=date(2027, 2, 1), shift="S1")

        tpl = JobTemplate.objects.create(
            code="TPL-1",
            name="Lubrication",
            description="Check bearings",
            default_equipment=eq,
            default_location=floc,
        )
        JobTemplateMaterial.objects.create(template=tpl, material=mat, qty=Decimal("2.50"))
        JobTemplateTool.objects.create(template=tpl, tool=tool, qty=Decimal("1.00"))

        job, off_roster = create_job(
            title="Lubricate Pump",
            work_date=date(2027, 2, 1),
            shift=s1,
            assignees=[p1, p2],
            template=tpl,
            actor=actor,
        )
        assert job.equipment == eq
        assert job.functional_location == floc
        assert JobMaterial.objects.filter(job=job, material=mat).exists()
        assert JobTool.objects.filter(job=job, tool=tool).exists()
        assert [p.pk for p in off_roster] == [p2.pk]
        assert AuditLog.objects.filter(action="job.create", entity_id=str(job.pk)).exists()
        assert job.status_events.count() == 1

    def test_update_job_optimistic_lock(self):
        s1, p1, p2, *_ = _seed_basics()
        actor = _make_user("upd_actor", "job.edit")
        job, _ = create_job(
            title="Original", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        updated, _ = update_job(
            job,
            title="Updated",
            work_date=date(2027, 2, 1),
            shift=s1,
            assignees=[p2],
            actor=actor,
            expected_version=1,
        )
        assert updated.version == 2
        assert updated.title == "Updated"
        assert [a.personnel_id for a in updated.assignees.all()] == [p2.pk]

        with pytest.raises(JobConflictError):
            update_job(
                updated,
                title="Stale",
                work_date=date(2027, 2, 1),
                shift=s1,
                assignees=[p1],
                actor=actor,
                expected_version=1,
            )

    def test_status_machine_timestamps_reasons_and_reopen(self):
        s1, p1, *_ = _seed_basics()
        actor = _make_user("st_actor", "job.status_update", "job.cancel_pending", "job.reopen")
        job, _ = create_job(
            title="Inspect", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )

        # Pending requires reason
        with pytest.raises(ValidationError):
            transition_job_status(job, Job.Status.PENDING, actor, reason="")

        # Belum -> Sedang sets started_at
        transition_job_status(job, Job.Status.SEDANG, actor)
        job.refresh_from_db()
        assert job.status == Job.Status.SEDANG
        assert job.started_at is not None
        assert job.finished_at is None

        # Sedang -> Selesai sets finished_at
        transition_job_status(job, Job.Status.SELESAI, actor)
        job.refresh_from_db()
        assert job.status == Job.Status.SELESAI
        assert job.finished_at is not None

        # Forbidden: Selesai -> Batal
        with pytest.raises(ValidationError):
            transition_job_status(job, Job.Status.BATAL, actor, reason="oops")

        # Re-open requires reason and clears finished_at
        with pytest.raises(ValidationError):
            transition_job_status(job, Job.Status.SEDANG, actor, reason="")
        transition_job_status(job, Job.Status.SEDANG, actor, reason="Recheck needed")
        job.refresh_from_db()
        assert job.status == Job.Status.SEDANG
        assert job.finished_at is None

    def test_attachments_compressed_base64_and_max_3(self):
        s1, p1, *_ = _seed_basics()
        actor = _make_user("att_actor", "job.status_update", "job.cancel_pending")
        job, _ = create_job(
            title="Photo Job", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        raw = _make_png_bytes()
        photos = [
            SimpleUploadedFile(f"p{i}.png", raw, content_type="image/png") for i in range(3)
        ]
        transition_job_status(job, Job.Status.PENDING, actor, reason="Waiting parts", photos=photos)
        atts = list(Attachment.objects.filter(job=job))
        assert len(atts) == 3
        assert atts[0].content_type == "image/jpeg"
        assert atts[0].payload_b64

        too_many = [
            SimpleUploadedFile(f"x{i}.png", raw, content_type="image/png") for i in range(4)
        ]
        with pytest.raises(ValidationError):
            transition_job_status(job, Job.Status.BATAL, actor, reason="Too many", photos=too_many)

    def test_checklist_toggle_and_readiness_percent(self):
        s1, p1, _, _, _, mat, tool = _seed_basics()
        actor = _make_user("chk_actor", "job.edit", "job.checklist_update")
        job, _ = create_job(
            title="Check Job", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=actor
        )
        assert compute_readiness_percent(job) is None

        m_item = add_job_material(job, mat, Decimal("1.00"), actor)
        t_item = add_job_tool(job, tool, Decimal("2.00"), actor)
        assert compute_readiness_percent(job) == 0

        toggle_material_ready(m_item, actor)
        assert compute_readiness_percent(job) == 50

        toggle_tool_ready(t_item, actor)
        assert compute_readiness_percent(job) == 100


class TestJobViewsAndPermissions:
    def test_views_and_permission_enforcement(self, client):
        s1, p1, _, _, _, mat, _tool = _seed_basics()
        tech = _make_user("tech1", "job.view", "job.status_update", "job.checklist_update")
        admin = _make_user(
            "admin1",
            "job.view",
            "job.create",
            "job.edit",
            "job.status_update",
            "job.cancel_pending",
            "job.checklist_update",
            "job.reopen",
        )
        job, _ = create_job(
            title="View Job", work_date=date(2027, 2, 1), shift=s1, assignees=[p1], actor=admin
        )
        m_item = add_job_material(job, mat, Decimal("1.00"), admin)
        raw = _make_png_bytes()
        photo = SimpleUploadedFile("ev.png", raw, content_type="image/png")
        transition_job_status(job, Job.Status.SEDANG, admin, photos=[photo])
        att = Attachment.objects.get(job=job)

        # Anonymous redirected
        assert client.get(reverse("job_list")).status_code == 302

        # Tech can view planning, detail, attachment, toggle checklist
        client.force_login(tech)
        assert client.get(f"{reverse('job_list')}?mode=day&date=2027-02-01").status_code == 200
        assert client.get(f"{reverse('job_list')}?mode=week&date=2027-02-01").status_code == 200
        assert client.get(reverse("job_detail", args=[job.pk])).status_code == 200
        att_res = client.get(reverse("job_attachment_view", args=[att.pk]))
        assert att_res.status_code == 200
        assert att_res["Content-Type"] == "image/jpeg"

        assert client.get(reverse("job_create")).status_code == 403
        assert client.get(reverse("job_edit", args=[job.pk])).status_code == 403
        assert (
            client.post(
                reverse("job_status_update", args=[job.pk]),
                {"to_status": "PENDING", "reason": "No perm"},
            ).status_code
            == 403
        )
        assert (
            client.post(reverse("job_material_toggle", args=[job.pk, m_item.pk])).status_code
            == 302
        )
        m_item.refresh_from_db()
        assert m_item.is_ready is True

        # Admin can create via POST
        client.force_login(admin)
        res = client.post(
            reverse("job_create"),
            {
                "title": "Created via View",
                "work_date": "2027-02-01",
                "shift": s1.pk,
                "assignees": [p1.pk],
            },
        )
        assert res.status_code == 302
        assert Job.objects.filter(title="Created via View").exists()

    def test_on_roster_toggle_defaults_and_auto_assign(self, client):
        s1, p1, p2, *_rest = _seed_basics()
        admin = _make_user("admin_roster", "job.view", "job.create", "job.edit")
        d = date(2027, 2, 10)
        RosterEntry.objects.create(personnel=p1, date=d, shift="S1")

        client.force_login(admin)
        # New job defaults to use_roster=True
        get_new = client.get(reverse("job_create"))
        assert get_new.status_code == 200
        assert get_new.context["use_roster"] is True

        # Empty roster when use_roster=on fails cleanly with helpful message
        res_empty = client.post(
            reverse("job_create"),
            {
                "title": "No Roster Job",
                "work_date": "2027-02-11",
                "shift": s1.pk,
                "use_roster": "on",
            },
        )
        assert res_empty.status_code == 200
        assert not Job.objects.filter(title="No Roster Job").exists()
        assert "No roster schedule" in res_empty.content.decode()

        # Rostered date auto-assigns only on-roster personnel (p1, not p2)
        res_ok = client.post(
            reverse("job_create"),
            {
                "title": "Roster Auto Job",
                "work_date": d.isoformat(),
                "shift": s1.pk,
                "use_roster": "on",
            },
        )
        assert res_ok.status_code == 302
        job = Job.objects.get(title="Roster Auto Job")
        assert list(job.assignees.values_list("personnel_id", flat=True)) == [p1.pk]

        # Edit job defaults to use_roster=False (manual mode)
        get_edit = client.get(reverse("job_edit", args=[job.pk]))
        assert get_edit.status_code == 200
        assert get_edit.context["use_roster"] is False
        assert p2.pk not in list(job.assignees.values_list("personnel_id", flat=True))

    def test_roster_preview_and_team_quick_select(self, client):
        from apps.master.models import Team

        s1, p1, *_rest = _seed_basics()
        tech = _make_user("tech_preview", "job.view")
        admin = _make_user("admin_preview", "job.view", "job.create", "job.edit")
        team = Team.objects.create(code="TM-A", name="Team Alpha")
        p1.team = team
        p1.save(update_fields=["team"])
        d = date(2027, 2, 12)
        RosterEntry.objects.create(personnel=p1, date=d, shift="S1")

        # Unauthenticated -> 401; tech without create/edit -> 403
        url = f"{reverse('job_roster_preview')}?work_date={d.isoformat()}&shift={s1.pk}"
        assert client.get(url).status_code == 401
        client.force_login(tech)
        assert client.get(url).status_code == 403

        # Admin gets JSON preview with on-roster personnel and roster_url
        client.force_login(admin)
        resp = client.get(url)
        assert resp.status_code == 200
        payload = resp.json()
        assert payload["shift_code"] == "S1"
        assert [p["id"] for p in payload["personnel"]] == [p1.pk]
        assert "week=" in payload["roster_url"]

        # Job form renders Team Alpha in quick-select and data-team-id on row
        form_page = client.get(reverse("job_create")).content.decode()
        assert "Team Alpha (1)" in form_page
        assert f'data-team-id="{team.pk}"' in form_page
