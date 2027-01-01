"""Tests for Team master CRUD and snapshot-based roster team assignment."""
from datetime import date

import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Personnel, Team
from apps.roster.models import RosterEntry
from apps.roster.services import assign_team_to_shift

pytestmark = pytest.mark.django_db


def _user(username="teamadmin", *perm_codes):
    role = None
    if perm_codes:
        role = Role.objects.create(code=f"role-{username}", name=f"Role {username}")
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


def test_team_crud_enforces_one_primary_team_per_personnel(client):
    user = _user("mastermgr", "master.view", "master.manage")
    client.force_login(user)

    p1 = Personnel.objects.create(code="P1", name="Andi", is_active=True)
    p2 = Personnel.objects.create(code="P2", name="Budi", is_active=True)

    # Create Team A with P1 and P2.
    resp = client.post(
        reverse("team_create"),
        {"code": "TIM-A", "name": "Team A", "description": "Squad A", "is_active": "on",
         "members": [p1.pk, p2.pk]},
    )
    assert resp.status_code == 302
    team_a = Team.objects.get(code="TIM-A")
    p1.refresh_from_db()
    p2.refresh_from_db()
    assert p1.team == team_a
    assert p2.team == team_a

    # Create Team B with P1 -> P1 moves from Team A to Team B (1 person = 1 primary team).
    resp = client.post(
        reverse("team_create"),
        {"code": "TIM-B", "name": "Team B", "is_active": "on", "members": [p1.pk]},
    )
    assert resp.status_code == 302
    team_b = Team.objects.get(code="TIM-B")
    p1.refresh_from_db()
    p2.refresh_from_db()
    assert p1.team == team_b
    assert p2.team == team_a
    assert team_a.members.count() == 1
    assert team_b.members.count() == 1

    # Verify server-side DataTable, member names, and CRUD buttons render on team list.
    list_resp = client.get(reverse("team_list"))
    assert list_resp.status_code == 200
    list_html = list_resp.content.decode()
    assert 'data-server-side="true"' in list_html
    assert "Andi" in list_html
    assert "Budi" in list_html
    assert reverse("team_create") in list_html
    assert reverse("team_update", args=[team_a.pk]) in list_html
    assert reverse("team_toggle_active", args=[team_a.pk]) in list_html


def test_team_views_enforce_permissions(client):
    plain = _user("plain")
    client.force_login(plain)
    assert client.get(reverse("team_list")).status_code == 403
    assert client.get(reverse("team_create")).status_code == 403

    team = Team.objects.create(code="TIM-X", name="Team X")
    assert client.post(reverse("team_toggle_active", args=[team.pk])).status_code == 403
    assert client.post(reverse("roster_team_assign"), {"team_id": team.pk}).status_code == 403


def test_team_toggle_active_soft_deactivates(client):
    user = _user("toggler", "master.manage")
    client.force_login(user)
    team = Team.objects.create(code="TIM-T", name="Team Toggle", is_active=True)

    resp = client.post(reverse("team_toggle_active", args=[team.pk]))
    assert resp.status_code == 302
    team.refresh_from_db()
    assert team.is_active is False


def test_assign_team_to_shift_snapshot_skip_and_overwrite():
    actor = _user("rostermgr", "roster.edit")
    team = Team.objects.create(code="TIM-A", name="Team A", is_active=True)
    p1 = Personnel.objects.create(code="P1", name="Andi", team=team, is_active=True)
    p2 = Personnel.objects.create(code="P2", name="Budi", team=team, is_active=True)
    Personnel.objects.create(code="P3", name="Inactive", team=team, is_active=False)

    # Pre-existing manual override for P1 on day 1.
    RosterEntry.objects.create(
        personnel=p1, date=date(2027, 2, 1), shift=RosterEntry.ShiftCode.S3, version=1
    )

    # Default overwrite=False skips P1 on Feb 1 and creates the rest.
    result = assign_team_to_shift(
        team=team,
        shift="S1",
        start_date=date(2027, 2, 1),
        end_date=date(2027, 2, 2),
        overwrite=False,
        actor=actor,
    )
    assert result == {"created": 3, "updated": 0, "skipped": 1, "member_count": 2}
    assert RosterEntry.objects.get(personnel=p1, date=date(2027, 2, 1)).shift == "S3"
    assert RosterEntry.objects.get(personnel=p1, date=date(2027, 2, 2)).shift == "S1"
    assert RosterEntry.objects.get(personnel=p2, date=date(2027, 2, 1)).shift == "S1"
    assert AuditLog.objects.filter(action="roster.team_assign", entity="Team").exists()

    # Overwrite=True replaces P1 on Feb 1 and bumps version.
    result2 = assign_team_to_shift(
        team=team,
        shift="S1",
        start_date=date(2027, 2, 1),
        end_date=date(2027, 2, 2),
        overwrite=True,
        actor=actor,
    )
    assert result2 == {"created": 0, "updated": 1, "skipped": 3, "member_count": 2}
    p1_feb1 = RosterEntry.objects.get(personnel=p1, date=date(2027, 2, 1))
    assert p1_feb1.shift == "S1"
    assert p1_feb1.version == 2

    # Removing P2 from team later must NOT alter existing historical roster entries.
    p2.team = None
    p2.save(update_fields=["team"])
    assert RosterEntry.objects.filter(personnel=p2, date=date(2027, 2, 1)).exists()


def test_roster_team_assign_view_posts_and_redirects(client):
    user = _user("rv", "roster.view", "roster.edit")
    client.force_login(user)
    team = Team.objects.create(code="TIM-V", name="Team View", is_active=True)
    p = Personnel.objects.create(code="PV1", name="Citra", team=team, is_active=True)

    grid_resp = client.get(reverse("roster_grid"))
    assert grid_resp.status_code == 200
    assert "Assign team" in grid_resp.content.decode()
    assert "TIM-V" in grid_resp.content.decode()

    resp = client.post(
        reverse("roster_team_assign"),
        {
            "week_start": "2027-02-01",
            "team_id": team.pk,
            "shift": "S2",
            "start_date": "2027-02-01",
            "end_date": "2027-02-03",
        },
    )
    assert resp.status_code == 302
    assert RosterEntry.objects.filter(personnel=p, shift="S2").count() == 3
