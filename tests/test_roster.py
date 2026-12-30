"""Tests for Phase 3 tasks P3-T01 through P3-T05 (roster model, services, views)."""
from datetime import date, time

import pytest
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Personnel, Shift
from apps.roster.models import RosterEntry
from apps.roster.services import (
    RosterConflictError,
    assign_personnel_to_shift,
    bulk_fill_roster,
    copy_previous_week,
    get_grid_data,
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


def _make_personnel(code: str, name: str, *, active: bool = True, ptype: str = "ORGANIK"):
    return Personnel.objects.create(code=code, name=name, type=ptype, is_active=active)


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


class TestRosterViews:
    def test_permissions_enforced(self, client):
        _seed_shifts()
        p1 = _make_personnel("P060", "Mona")
        viewer = _make_user("viewer1", "roster.view")
        none_user = _make_user("none1")

        # Anonymous -> redirect to login
        res = client.get(reverse("roster_grid"))
        assert res.status_code == 302

        # Authenticated without roster.view -> 403
        client.force_login(none_user)
        assert client.get(reverse("roster_grid")).status_code == 403
        assert client.get(reverse("roster_shift_view")).status_code == 403

        # Viewer can read, cannot mutate
        client.force_login(viewer)
        assert client.get(reverse("roster_grid")).status_code == 200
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
