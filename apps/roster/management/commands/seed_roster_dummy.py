"""Seed dummy roster for a month (default: Jan 2027). Idempotent for the target range."""
from __future__ import annotations

from datetime import date, timedelta

from django.core.management.base import BaseCommand

from apps.master.models import Personnel, Team
from apps.roster.models import RosterEntry

SHIFTS = ["S1", "S2", "S3"]


class Command(BaseCommand):
    help = (
        "Seed dummy roster: 4-on/2-off per team, 3 persons/shift "
        "(2 ORG + 1 TAD), team-based. Idempotent for range."
    )

    def add_arguments(self, parser):
        parser.add_argument("--month", type=int, default=1)
        parser.add_argument("--year", type=int, default=2027)
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing roster entries in range before seeding",
        )

    def handle(self, *args, **options):
        year = int(options["year"])
        month = int(options["month"])
        start = date(year, month, 1)
        # end = last day of month
        next_month = date(year + (month // 12), (month % 12) + 1, 1)
        end = next_month - timedelta(days=1)

        teams = list(Team.objects.filter(is_active=True).order_by("code"))
        if not teams:
            self.stdout.write(self.style.WARNING("No active teams found; nothing to seed."))
            return

        team_members: dict[int, list[Personnel]] = {}
        for team in teams:
            members = list(team.members.filter(is_active=True).order_by("type", "name"))
            team_members[team.pk] = members
            org = sum(1 for m in members if m.type == Personnel.Type.ORGANIK)
            tad = sum(1 for m in members if m.type == Personnel.Type.TAD)
            if len(members) != 3 or org != 2 or tad != 1:
                self.stdout.write(
                    self.style.WARNING(
                        f"Team {team.code} has {len(members)} active members "
                        f"(ORG={org}, TAD={tad}); expected 3 (2 ORG, 1 TAD). "
                        "Seeding anyway."
                    )
                )

        team_personnel_ids = list(
            Personnel.objects.filter(team__in=teams, is_active=True).values_list("id", flat=True)
        )

        if options["clear"]:
            deleted, _ = RosterEntry.objects.filter(date__gte=start, date__lte=end).delete()
            self.stdout.write(f"Cleared {deleted} roster entries for {start}..{end}.")

        def is_on(team_index: int, day: date) -> bool:
            # 4 work, 2 off, staggered by team index
            daynum = (day - start).days
            return ((daynum + team_index) % 6) < 4

        created = 0
        updated = 0
        days = (end - start).days + 1
        for i in range(days):
            day = start + timedelta(days=i)
            on_teams = [(idx, t) for idx, t in enumerate(teams) if is_on(idx, day)]

            mapping: list[tuple[Team, str]] = []
            for j, (_, team) in enumerate(on_teams[:3]):
                mapping.append((team, SHIFTS[j]))
            if len(on_teams) > 3:
                # extra team doubles a shift (rotates by day) => 6 persons on that shift
                extra_shift = SHIFTS[i % 3]
                mapping.append((on_teams[3][1], extra_shift))

            on_ids: set[int] = set()
            for team, shift in mapping:
                for person in team_members.get(team.pk, []):
                    _, was_created = RosterEntry.objects.update_or_create(
                        personnel=person,
                        date=day,
                        defaults={"shift": shift},
                    )
                    created += int(was_created)
                    updated += int(not was_created)
                    on_ids.add(person.pk)

            # team members not assigned that day -> OFF (keeps grid explicit/team-based)
            for pid in team_personnel_ids:
                if pid in on_ids:
                    continue
                _, was_created = RosterEntry.objects.update_or_create(
                    personnel_id=pid,
                    date=day,
                    defaults={"shift": RosterEntry.ShiftCode.OFF},
                )
                created += int(was_created)
                updated += int(not was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Roster seeded for {start:%B %Y} ({start}..{end}): "
                f"{len(teams)} teams, {len(team_personnel_ids)} team personnel, "
                f"{created} created, {updated} updated."
            )
        )
