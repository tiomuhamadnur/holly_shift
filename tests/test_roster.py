"""Tests for Phase 3 tasks P3-T01 through P3-T05 (roster model, services, views)."""
from datetime import date, time

import pytest
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Personnel, Shift, Team
from apps.roster.models import RosterEntry
from apps.roster.services import (
    RosterConflictError,
    assign_personnel_to_shift,
    bulk_fill_roster,
    copy_previous_week,
    get_grid_data,
    get_roster_calendar_data,
    get_shift_board_data,
    parse_date_param,
    remove_personnel_from_shift,
    replace_personnel_in_shift,
    set_roster_cell,
    week_dates,
    week_start_for,
)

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


def _make_personnel(
    code: str,
    name: str,
    *,
    active: bool = True,
    ptype: str = "ORGANIK",
    team: Team | None = None,
):
    return Personnel.objects.create(
        code=code, name=name, type=ptype, is_active=active, team=team
    )


def _seed_shifts():
    Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        spans_midnight=False,
        order=1,
    )
    Shift.objects.create(
        code="S2",
        name="Shift 2",
        start_time=time(14, 0),
        end_time=time(23, 0),
        spans_midnight=False,
        order=2,
    )
    Shift.objects.create(
        code="S3",
        name="Shift 3",
        start_time=time(22, 0),
        end_time=time(7, 0),
        spans_midnight=True,
        order=3,
    )


class TestRosterModel:
    def test_unique_personnel_date_constraint(self):
        person = _make_personnel("P001", "Alice")
        RosterEntry.objects.create(personnel=person, date=date(2027, 1, 11), shift="S1")
        with pytest.raises(IntegrityError):
            RosterEntry.objects.create(personnel=person, date=date(2027, 1, 11), shift="S2")

    def test_defaults_and_str(self):
        person = _make_personnel("P002", "Bob")
        entry = RosterEntry.objects.create(personnel=person, date=date(2027, 1, 11))
        assert entry.shift == RosterEntry.ShiftCode.OFF
        assert entry.version == 1
        assert "P002" in str(entry)
        assert "OFF" in str(entry)

    def test_personnel_protect_on_delete(self):
        person = _make_personnel("P003", "Cara")
        RosterEntry.objects.create(personnel=person, date=date(2027, 1, 11), shift="S3")
        with pytest.raises(ProtectedError):
            person.delete()


class TestRosterServices:
    def test_week_helpers_and_parse(self):
        wed = date(2027, 1, 13)
        monday = week_start_for(wed)
        assert monday == date(2027, 1, 11)
        days = week_dates(wed)
        assert len(days) == 7
        assert days[0] == date(2027, 1, 11)
        assert days[-1] == date(2027, 1, 17)
        assert parse_date_param("2027-01-15") == date(2027, 1, 15)
        assert parse_date_param("not-a-date", fallback=monday) == monday

    def test_set_roster_cell_create_update_conflict_and_audit(self):
        actor = _make_user("editor1", "roster.view", "roster.edit")
        person = _make_personnel("P010", "Dina")
        day = date(2027, 1, 11)

        entry, created = set_roster_cell(person, day, "S1", actor)
        assert created is True
        assert entry.shift == "S1"
        assert entry.version == 1
        assert AuditLog.objects.filter(action="roster.create", entity_id=str(entry.pk)).exists()

        # No-op when same shift
        entry2, created2 = set_roster_cell(person, day, "S1", actor, expected_version=1)
        assert created2 is False
        assert entry2.version == 1

        # Update increments version and audits
        entry3, _ = set_roster_cell(person, day, "S2", actor, expected_version=1)
        assert entry3.shift == "S2"
        assert entry3.version == 2
        log = AuditLog.objects.filter(action="roster.update", entity_id=str(entry.pk)).first()
        assert log is not None
        assert log.before["shift"] == "S1"
        assert log.after["shift"] == "S2"

        # Stale version raises conflict
        with pytest.raises(RosterConflictError) as exc_info:
            set_roster_cell(person, day, "S3", actor, expected_version=1)
        assert exc_info.value.current.version == 2
        assert exc_info.value.current.shift == "S2"

        # force bypasses version check
        entry4, _ = set_roster_cell(person, day, "S3", actor, expected_version=1, force=True)
        assert entry4.shift == "S3"
        assert entry4.version == 3

    def test_bulk_fill_roster(self):
        actor = _make_user("bulk1", "roster.edit")
        p1 = _make_personnel("P020", "Eko")
        p2 = _make_personnel("P021", "Fani")
        p_inactive = _make_personnel("P022", "Gita", active=False)

        stats = bulk_fill_roster(
            [p1.pk, p2.pk, p_inactive.pk],
            date(2027, 1, 11),
            date(2027, 1, 13),
            "S1",
            actor,
        )
        assert stats == {"created": 6, "updated": 0, "unchanged": 0}
        assert not RosterEntry.objects.filter(personnel=p_inactive).exists()

        stats2 = bulk_fill_roster(
            [p1.pk], date(2027, 1, 11), date(2027, 1, 12), "S2", actor
        )
        assert stats2 == {"created": 0, "updated": 2, "unchanged": 0}

        with pytest.raises(ValueError):
            bulk_fill_roster([p1.pk], date(2027, 1, 15), date(2027, 1, 11), "S1", actor)

    def test_copy_previous_week(self):
        actor = _make_user("copy1", "roster.edit")
        p1 = _make_personnel("P030", "Hadi")
        prev_mon = date(2027, 1, 4)
        curr_mon = date(2027, 1, 11)

        set_roster_cell(p1, prev_mon, "S1", actor)
        set_roster_cell(p1, date(2027, 1, 5), "S2", actor)
        set_roster_cell(p1, curr_mon, "S3", actor)  # existing in target week

        stats = copy_previous_week(curr_mon, actor, overwrite=False)
        assert stats == {"created": 1, "updated": 0, "skipped": 1}
        assert RosterEntry.objects.get(personnel=p1, date=curr_mon).shift == "S3"
        assert RosterEntry.objects.get(personnel=p1, date=date(2027, 1, 12)).shift == "S2"

        stats_overwrite = copy_previous_week(curr_mon, actor, overwrite=True)
        assert stats_overwrite == {"created": 0, "updated": 1, "skipped": 1}
        assert RosterEntry.objects.get(personnel=p1, date=curr_mon).shift == "S1"

    def test_shift_board_assign_remove_replace(self):
        _seed_shifts()
        actor = _make_user("shift1", "roster.edit")
        p1 = _make_personnel("P040", "Indra")
        p2 = _make_personnel("P041", "Joko")
        day = date(2027, 1, 11)

        assign_personnel_to_shift(p1, day, "S1", actor)
        assign_personnel_to_shift(p2, day, "S2", actor)

        board = get_shift_board_data(day)
        s1_panel = next(p for p in board["panels"] if p["shift"].code == "S1")
        assert [item["personnel"].pk for item in s1_panel["items"]] == [p1.pk]

        # Swap p1 (S1) with p2 (S2)
        replace_personnel_in_shift(p1, p2, day, "S1", actor)
        assert RosterEntry.objects.get(personnel=p1, date=day).shift == "S2"
        assert RosterEntry.objects.get(personnel=p2, date=day).shift == "S1"

        remove_personnel_from_shift(p2, day, actor)
        assert RosterEntry.objects.get(personnel=p2, date=day).shift == "OFF"

        with pytest.raises(ValueError):
            replace_personnel_in_shift(p1, p1, day, "S2", actor)

    def test_grid_data_filters(self):
        _make_personnel("P050", "Kiki", ptype="ORGANIK")
        _make_personnel("P051", "Lina", ptype="TAD")
        data = get_grid_data(date(2027, 1, 13), query="Kiki")
        assert len(data["rows"]) == 1
        assert data["rows"][0]["personnel"].code == "P050"

        data_tad = get_grid_data(date(2027, 1, 13), personnel_type="TAD")
        assert len(data_tad["rows"]) == 1
        assert data_tad["rows"][0]["personnel"].code == "P051"

    def test_grid_data_groups_personnel_by_team(self):
        alpha = Team.objects.create(code="T-A", name="Alpha")
        beta = Team.objects.create(code="T-B", name="Beta")
        _make_personnel("P056", "Zara", team=alpha)
        _make_personnel("P057", "Andi", team=alpha)
        _make_personnel("P058", "Bimo", team=beta)
        _make_personnel("P059", "Nino")

        data = get_grid_data(date(2027, 1, 13))
        groups = data["team_groups"]
        assert [group["team"].code if group["team"] else None for group in groups] == [
            "T-A",
            "T-B",
            None,
        ]
        assert [group["member_count"] for group in groups] == [2, 1, 1]
        assert [row["personnel"].name for row in groups[0]["rows"]] == ["Andi", "Zara"]

        filtered = get_grid_data(date(2027, 1, 13), query="Andi")
        assert len(filtered["team_groups"]) == 1
        assert filtered["team_groups"][0]["member_count"] == 1

    def test_roster_calendar_groups_and_filters(self):
        _seed_shifts()
        Shift.objects.create(
            code="OH",
            name="Office Hour",
            start_time=time(8, 0),
            end_time=time(17, 0),
            order=4,
        )
        team_a = Team.objects.create(code="T-A", name="Team Alpha")
        team_b = Team.objects.create(code="T-B", name="Team Beta")
        raka = _make_personnel("P052", "Raka", team=team_a)
        sari = _make_personnel("P053", "Sari", ptype="TAD", team=team_a)
        bimo = _make_personnel("P054", "Bimo", team=team_b)
        inactive = _make_personnel("P055", "Nonaktif", active=False, team=team_a)
        monday = date(2027, 1, 11)
        RosterEntry.objects.create(personnel=raka, date=monday, shift="S1")
        RosterEntry.objects.create(personnel=sari, date=monday, shift="S2")
        RosterEntry.objects.create(personnel=bimo, date=date(2027, 1, 12), shift="OH")
        RosterEntry.objects.create(personnel=inactive, date=monday, shift="S1")

        data = get_roster_calendar_data(date(2027, 1, 13))
        assert data["week_start"] == monday
        assert data["week_end"] == date(2027, 1, 17)
        assert data["selected_shifts"] == ["S1", "S2", "S3", "OH"]
        assert [row["shift"].code for row in data["shift_rows"]] == [
            "S1",
            "S2",
            "S3",
            "OH",
        ]
        assert all(len(row["cells"]) == 7 for row in data["shift_rows"])
        assert data["shift_rows"][0]["cells"][0]["members"] == [raka]
        monday_groups = {
            group["shift"].code: group["members"] for group in data["days"][0]["shift_groups"]
        }
        assert monday_groups["S1"] == [raka]
        assert monday_groups["S2"] == [sari]
        tuesday_oh = next(
            group for group in data["days"][1]["shift_groups"] if group["shift"].code == "OH"
        )
        assert tuesday_oh["members"] == [bimo]

        only_s1 = get_roster_calendar_data(monday, shift_codes=["S1"])
        assert only_s1["selected_shifts"] == ["S1"]
        assert len(only_s1["shift_rows"]) == 1
        assert all(
            [group["shift"].code for group in day["shift_groups"]] == ["S1"]
            for day in only_s1["days"]
        )
        by_name = get_roster_calendar_data(monday, query="Raka")
        assert sum(day["total"] for day in by_name["days"]) == 1
        by_type = get_roster_calendar_data(monday, personnel_type="TAD")
        assert sum(day["total"] for day in by_type["days"]) == 1
        by_team = get_roster_calendar_data(monday, team_id=str(team_b.pk))
        assert sum(day["total"] for day in by_team["days"]) == 1


class TestRosterViews:
    def test_permissions_enforced(self, client):
        _seed_shifts()
        p1 = _make_personnel("P060", "Mona")
        viewer = _make_user("viewer1", "roster.view")
        none_user = _make_user("none1")

        # Anonymous -> redirect to login
        res = client.get(reverse("roster_grid"))
        assert res.status_code == 302
        assert client.get(reverse("roster_calendar")).status_code == 302

        # Authenticated without roster.view -> 403
        client.force_login(none_user)
        assert client.get(reverse("roster_grid")).status_code == 403
        assert client.get(reverse("roster_calendar")).status_code == 403
        assert client.get(reverse("roster_shift_view")).status_code == 403

        # Viewer can read, cannot mutate
        client.force_login(viewer)
        assert client.get(reverse("roster_grid")).status_code == 200
        assert client.get(reverse("roster_calendar")).status_code == 200
        assert client.get(reverse("roster_shift_view")).status_code == 200
        for name, data in [
            ("roster_cell_update", {"personnel_id": p1.pk, "date": "2027-01-11", "shift": "S1"}),
            (
                "roster_bulk_fill",
                {
                    "personnel_ids": [p1.pk],
                    "start_date": "2027-01-11",
                    "end_date": "2027-01-12",
                    "shift": "S1",
                },
            ),
            ("roster_copy_previous", {"week_start": "2027-01-11"}),
            ("roster_shift_assign", {"personnel_id": p1.pk, "date": "2027-01-11", "shift": "S1"}),
            ("roster_shift_remove", {"personnel_id": p1.pk, "date": "2027-01-11"}),
            (
                "roster_shift_replace",
                {
                    "old_personnel_id": p1.pk,
                    "new_personnel_id": p1.pk,
                    "date": "2027-01-11",
                    "shift": "S1",
                },
            ),
        ]:
            assert client.post(reverse(name), data).status_code == 403

    def test_cell_update_json_and_conflict(self, client):
        p1 = _make_personnel("P070", "Nino")
        editor = _make_user("editor2", "roster.view", "roster.edit")
        client.force_login(editor)

        res = client.post(
            reverse("roster_cell_update"),
            {"personnel_id": p1.pk, "date": "2027-01-11", "shift": "S1", "version": 0},
            HTTP_ACCEPT="application/json",
        )
        assert res.status_code == 200
        payload = res.json()
        assert payload["ok"] is True
        assert payload["shift"] == "S1"
        assert payload["version"] == 1

        # Stale version returns 409
        res_stale = client.post(
            reverse("roster_cell_update"),
            {"personnel_id": p1.pk, "date": "2027-01-11", "shift": "S2", "version": 0},
            HTTP_ACCEPT="application/json",
        )
        assert res_stale.status_code == 409
        stale_payload = res_stale.json()
        assert stale_payload["conflict"] is True
        assert stale_payload["current_shift"] == "S1"
        assert stale_payload["current_version"] == 1

    def test_bulk_copy_and_shift_actions_via_views(self, client):
        _seed_shifts()
        p1 = _make_personnel("P080", "Omar")
        p2 = _make_personnel("P081", "Pia")
        editor = _make_user("editor3", "roster.view", "roster.edit")
        client.force_login(editor)

        res_bulk = client.post(
            reverse("roster_bulk_fill"),
            {
                "week_start": "2027-01-04",
                "personnel_ids": [p1.pk],
                "start_date": "2027-01-04",
                "end_date": "2027-01-05",
                "shift": "S1",
            },
        )
        assert res_bulk.status_code == 302
        assert RosterEntry.objects.filter(personnel=p1, shift="S1").count() == 2

        res_copy = client.post(
            reverse("roster_copy_previous"), {"week_start": "2027-01-11"}
        )
        assert res_copy.status_code == 302
        assert RosterEntry.objects.get(personnel=p1, date=date(2027, 1, 11)).shift == "S1"

        res_assign = client.post(
            reverse("roster_shift_assign"),
            {"personnel_id": p2.pk, "date": "2027-01-11", "shift": "S2"},
        )
        assert res_assign.status_code == 302
        assert RosterEntry.objects.get(personnel=p2, date=date(2027, 1, 11)).shift == "S2"

        res_replace = client.post(
            reverse("roster_shift_replace"),
            {
                "old_personnel_id": p1.pk,
                "new_personnel_id": p2.pk,
                "date": "2027-01-11",
                "shift": "S1",
            },
        )
        assert res_replace.status_code == 302
        assert RosterEntry.objects.get(personnel=p1, date=date(2027, 1, 11)).shift == "S2"
        assert RosterEntry.objects.get(personnel=p2, date=date(2027, 1, 11)).shift == "S1"

        res_remove = client.post(
            reverse("roster_shift_remove"),
            {"personnel_id": p2.pk, "date": "2027-01-11"},
        )
        assert res_remove.status_code == 302
        assert RosterEntry.objects.get(personnel=p2, date=date(2027, 1, 11)).shift == "OFF"

    def test_roster_calendar_view_is_read_only(self, client):
        _seed_shifts()
        Shift.objects.create(
            code="OH",
            name="Office Hour",
            start_time=time(8, 0),
            end_time=time(17, 0),
            order=4,
        )
        person = _make_personnel("P082", "Rani")
        viewer = _make_user("viewer_calendar", "roster.view")
        set_roster_cell(person, date(2027, 1, 11), "S1", viewer)
        client.force_login(viewer)

        response = client.get(reverse("roster_calendar"), {"week": "2027-01-11"})
        assert response.status_code == 200
        html = response.content.decode()
        assert "Roster Calendar" in html
        assert "Rani" in html
        assert "Roster Planner" in html
        assert '<form method="get"' in html
        assert reverse("roster_cell_update") not in html
        assert reverse("roster_shift_assign") not in html
        assert 'name="shift"' in html
        assert 'id="roster-calendar-grid"' in html
        assert "data-calendar-members" in html
        assert "data-calendar-member" in html
        assert "No one assigned" not in html
        for shift_code in ("s1", "s2", "s3", "oh"):
            assert f"roster-shift-{shift_code}" in html

        hidden_s1 = client.get(
            reverse("roster_calendar"),
            {"week": "2027-01-11", "shift": ["S2"]},
        )
        assert hidden_s1.status_code == 200
        assert "Rani" not in hidden_s1.content.decode()

    def test_planner_tabs_team_groups_and_daily_cards(self, client):
        _seed_shifts()
        Shift.objects.create(
            code="OH",
            name="Office Hour",
            start_time=time(8, 0),
            end_time=time(17, 0),
            order=4,
        )
        team = Team.objects.create(code="T-UI", name="Team Alpha")
        _make_personnel("P083", "Sinta", team=team)
        viewer = _make_user("viewer_planner_layout", "roster.view")
        client.force_login(viewer)

        weekly = client.get(reverse("roster_grid"), {"week": "2027-01-11"})
        assert weekly.status_code == 200
        weekly_html = weekly.content.decode()
        assert "Weekly by Personnel" in weekly_html
        assert "Daily by Shift" in weekly_html
        assert "View Calendar" in weekly_html
        assert "Team Alpha" in weekly_html
        assert "data-team-group" in weekly_html
        assert "data-team-expand-all" in weekly_html
        assert "data-team-collapse-all" in weekly_html
        assert 'aria-current="page"' in weekly_html
        assert "Roster by Shift" not in weekly_html
        assert "roster.js?v=" in weekly_html

        daily = client.get(reverse("roster_shift_view"), {"date": "2027-01-11"})
        assert daily.status_code == 200
        daily_html = daily.content.decode()
        assert "Weekly by Personnel" in daily_html
        assert "Daily by Shift" in daily_html
        assert "xl:grid-cols-4" in daily_html
        assert "roster-shift-oh" in daily_html
        assert "<details" in daily_html
        assert "collapse-arrow" in daily_html
        assert 'aria-current="page"' in daily_html
        assert "Roster by Shift" not in daily_html
