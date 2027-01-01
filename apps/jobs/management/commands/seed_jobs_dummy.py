"""Seed dummy job planning matching actual roster entries for a month (default: Jan 2027)."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.jobs.models import Job
from apps.jobs.services import create_job
from apps.master.models import Equipment, FunctionalLocation, JobTemplate, Personnel, Shift
from apps.roster.models import RosterEntry

JOB_CATALOG = [
    ("Inspeksi Eskalator Harian", "Pemeriksaan fungsi sensor, handrail, dan step eskalator."),
    ("PM Pompa Air Bulanan", "Pengecekan tekanan, kebocoran seal, dan arus motor pompa."),
    ("Pengecekan PSD Pintu Peron", "Uji buka-tutup dan inspeksi sensor keamanan pintu peron."),
    ("Pemeriksaan Chiller HVAC", "Monitoring suhu, tekanan refrigeran, dan kebersihan filter."),
    ("Inspeksi Panel Listrik Shift", "Pengecekan tegangan, suhu terminal, dan indikator alarm."),
    ("Pembersihan Drainase & Sump Pit", "Pemeriksaan level air dan uji pompa sump pit."),
]


class Command(BaseCommand):
    help = (
        "Seed dummy jobs for a month using the exact on-roster personnel "
        "for each (date, shift). Idempotent per (work_date, shift, title)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--month", type=int, default=1)
        parser.add_argument("--year", type=int, default=2027)
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing jobs in target date range before seeding.",
        )

    def handle(self, *args, **options):
        year = int(options["year"])
        month = int(options["month"])
        start = date(year, month, 1)
        next_month = date(year + (month // 12), (month % 12) + 1, 1)
        end = next_month - timedelta(days=1)

        if options["clear"]:
            deleted, _ = Job.objects.filter(work_date__gte=start, work_date__lte=end).delete()
            self.stdout.write(f"Cleared {deleted} job(s) for {start}..{end}.")

        shift_map = {s.code: s for s in Shift.objects.filter(is_active=True)}
        templates = list(JobTemplate.objects.filter(is_active=True).order_by("code"))
        equipments = list(
            Equipment.objects.filter(is_active=True).exclude(code="").order_by("code")
        )
        flocs = list(FunctionalLocation.objects.filter(is_active=True).order_by("code"))
        actor = get_user_model().objects.filter(is_superuser=True).order_by("id").first()

        entries = (
            RosterEntry.objects.filter(
                date__gte=start,
                date__lte=end,
                personnel__is_active=True,
            )
            .exclude(shift="OFF")
            .select_related("personnel")
            .order_by("date", "shift", "personnel__name", "personnel__code")
        )

        grouped: dict[tuple[date, str], list[Personnel]] = defaultdict(list)
        for entry in entries:
            if entry.shift in shift_map:
                grouped[(entry.date, entry.shift)].append(entry.personnel)

        if not grouped:
            self.stdout.write(
                self.style.WARNING(f"No active roster entries found for {start}..{end}.")
            )
            return

        created = 0
        skipped = 0
        off_roster_total = 0

        with transaction.atomic():
            for idx, ((work_date, shift_code), assignees) in enumerate(sorted(grouped.items())):
                shift = shift_map[shift_code]
                title, description = JOB_CATALOG[idx % len(JOB_CATALOG)]
                if Job.objects.filter(work_date=work_date, shift=shift, title=title).exists():
                    skipped += 1
                    continue

                template = templates[idx % len(templates)] if templates and idx % 2 == 0 else None
                equipment = (
                    template.default_equipment
                    if template and template.default_equipment_id
                    else (equipments[idx % len(equipments)] if equipments else None)
                )
                floc = (
                    template.default_location
                    if template and template.default_location_id
                    else (flocs[idx % len(flocs)] if flocs else None)
                )

                _, off_roster = create_job(
                    title=title,
                    description=description,
                    template=template,
                    equipment=equipment,
                    functional_location=floc,
                    work_date=work_date,
                    shift=shift,
                    assignees=assignees,
                    actor=actor,
                )
                created += 1
                off_roster_total += len(off_roster)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created} job(s) for {start}..{end} "
                f"(skipped={skipped}, off_roster={off_roster_total})."
            )
        )
