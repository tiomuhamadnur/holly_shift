"""Timezone configuration regression tests (DEC-23)."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from django.conf import settings
from django.db import connection
from django.utils import timezone

pytestmark = pytest.mark.django_db
JKT = ZoneInfo("Asia/Jakarta")


def test_django_timezone_is_asia_jakarta():
    assert settings.TIME_ZONE == "Asia/Jakarta"
    assert settings.USE_TZ is True


def test_local_now_is_wib():
    local = timezone.localtime(timezone.now())
    assert local.utcoffset().total_seconds() == 7 * 3600


def test_database_session_timezone_is_asia_jakarta():
    with connection.cursor() as cursor:
        cursor.execute("SHOW timezone")
        value = cursor.fetchone()[0]
    assert value == "Asia/Jakarta"


def test_database_timestamp_display_is_wib():
    instant = datetime(2027, 2, 2, 1, 0, tzinfo=ZoneInfo("UTC"))
    with connection.cursor() as cursor:
        cursor.execute("SELECT %s::timestamptz", [instant])
        rendered = str(cursor.fetchone()[0])
    assert "+07" in rendered
