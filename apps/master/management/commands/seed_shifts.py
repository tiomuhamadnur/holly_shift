"""Seed the operating shifts (S1/S2/S3/OH). Idempotent: existing edits are preserved."""
from datetime import time

from django.core.management.base import BaseCommand

from apps.master.models import Shift

SHIFTS = (
    {
        "code": "S1",
        "name": "Shift 1",
        "start_time": time(6, 0),
        "end_time": time(15, 0),
        "spans_midnight": False,
        "order": 1,
    },
    {
        "code": "S2",
        "name": "Shift 2",
        "start_time": time(14, 0),
        "end_time": time(23, 0),
        "spans_midnight": False,
        "order": 2,
    },
    {
        "code": "S3",
        "name": "Shift 3",
        "start_time": time(22, 0),
        "end_time": time(7, 0),
        "spans_midnight": True,
        "order": 3,
    },
    {
        "code": "OH",
        "name": "Office Hour",
        "start_time": time(8, 0),
        "end_time": time(17, 0),
        "spans_midnight": False,
        "order": 4,
    },
)


class Command(BaseCommand):
    help = "Create the S1/S2/S3/OH shifts with their default times (idempotent)."

    def handle(self, *args, **options):
        created = 0
        for seed in SHIFTS:
            _, was_created = Shift.objects.get_or_create(
                code=seed["code"],
                defaults={key: value for key, value in seed.items() if key != "code"},
            )
            created += int(was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Shifts ready ({created} created, {len(SHIFTS) - created} existing)."
            )
        )
