from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from app.core.history import (
    UnknownTimeZoneError,
    history_csv,
    history_totals,
    period_start,
    resolve_zone,
    session_value,
)

LONDON = ZoneInfo("Europe/London")


def session(seconds, rate, *, concurrent=False, **extra):
    return {"total_seconds": seconds, "hourly_rate": Decimal(rate), "concurrent": concurrent, **extra}


def test_periods_start_at_local_midnight():
    now = datetime(2026, 7, 16, 9, 30, tzinfo=LONDON)  # a Thursday in summer time
    assert period_start("today", now) == datetime(2026, 7, 16, tzinfo=LONDON)
    assert period_start("week", now) == datetime(2026, 7, 13, tzinfo=LONDON)
    assert period_start("month", now) == datetime(2026, 7, 1, tzinfo=LONDON)
    assert period_start("all", now) is None


def test_period_start_keeps_the_offset_of_its_own_date():
    # The clocks went forward on 29 March 2026; the month began in winter time.
    now = datetime(2026, 3, 30, 12, tzinfo=LONDON)
    start = period_start("month", now)
    assert start.utcoffset().total_seconds() == 0
    assert start.astimezone(timezone.utc) == datetime(2026, 3, 1, tzinfo=timezone.utc)


def test_unknown_zone_is_refused():
    assert resolve_zone(None) is None
    assert resolve_zone("Europe/London") == LONDON
    with pytest.raises(UnknownTimeZoneError):
        resolve_zone("Mars/Olympus")


def test_values_and_totals_use_exact_decimals():
    assert session_value(1800, Decimal("55.50")) == Decimal("27.75")
    assert session_value(1, Decimal("0.01")) == Decimal("0.00")
    # 3 x 0.0049... would be 0.00 if each were rounded first.
    totals = history_totals([session(1, "17.73"), session(1, "17.73"), session(1, "17.73", concurrent=True)])
    assert totals == {
        "session_count": 3,
        "total_seconds": 3,
        "total_value": Decimal("0.01"),
        "concurrent": True,
    }
    assert history_totals([]) == {
        "session_count": 0,
        "total_seconds": 0,
        "total_value": Decimal("0.00"),
        "concurrent": False,
    }


def test_csv_uses_the_requested_zone_and_quotes_every_field():
    row = session(
        5400,
        "60",
        started_at=datetime(2026, 7, 16, 8, 0, tzinfo=timezone.utc),
        stopped_at=datetime(2026, 7, 16, 9, 30, tzinfo=timezone.utc),
        project='Client "A"',
        work_type="Development",
        description="Line one, two",
        stop_reason="manual",
    )
    lines = history_csv([row], LONDON).split("\r\n")
    assert lines[0].startswith('"Date","Start","End","Seconds"')
    assert lines[1] == '"16 Jul","09:00","10:30","5400","Client ""A""","Development","Line one, two","Manual","60"'
