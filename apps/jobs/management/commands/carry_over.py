"""Idempotent carry-over management command (BR-03, FR-OPS-02)."""
import logging
from datetime import date

from django.core.management.base import BaseCommand, CommandError

from apps.jobs.carry_over import resolve_ending_shift, run_carry_over
from apps.master.models import Shift

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Move unfinished (Belum/Sedang) jobs from an ending shift to the next shift."

    def add_arguments(self, parser):
        parser.add_argument(
            "--shift",
            help="Explicit shift code (e.g. S1, S2, S3). Defaults to the shift that just ended.",
        )
        parser.add_argument(
            "--date",
            help="Operational date (YYYY-MM-DD) for --shift.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Report how many jobs would be moved without modifying the database.",
        )

    def handle(self, *args, **options):
        shift_code = options.get("shift")
        raw_date = options.get("date")
        dry_run = bool(options.get("dry_run"))

        if shift_code:
            try:
                from_shift = Shift.objects.get(code=shift_code.upper(), is_active=True)
            except Shift.DoesNotExist as exc:
                raise CommandError(f"Unknown active shift: {shift_code}") from exc
            if not raw_date:
                raise CommandError("--date YYYY-MM-DD is required when --shift is given.")
            try:
                from_date = date.fromisoformat(raw_date)
            except ValueError as exc:
                raise CommandError(f"Invalid --date: {raw_date}") from exc
        else:
            from_date, from_shift = resolve_ending_shift()

        stats = run_carry_over(from_date, from_shift, dry_run=dry_run)
        summary = (
            f"carry_over {from_date.isoformat()} {from_shift.code} "
            f"(dry_run={dry_run}): moved={stats['moved']} "
            f"would_move={stats['would_move']} skipped={stats['skipped']}"
        )
        logger.info(summary)
        self.stdout.write(summary)
