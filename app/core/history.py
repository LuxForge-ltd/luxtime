"""History periods, totals and CSV rows for stopped work sessions."""

from __future__ import annotations

import csv
import io
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta, tzinfo
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.errors import DomainError

HistoryPeriod = Literal["today", "week", "month", "all"]
CENTS = Decimal("0.01")
CSV_HEADER = (
    "Date",
    "Start",
    "End",
    "Seconds",
    "Project",
    "Work type",
    "Description",
    "Stop reason",
    "Rate",
)


class UnknownTimeZoneError(DomainError):
    """The requested IANA time zone is not known on this machine."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Unknown time zone: {name}")


def resolve_zone(name: str | None) -> tzinfo | None:
    """Return the named zone, or None for the machine's own local time."""
    if not name:
        return None
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise UnknownTimeZoneError(name) from error


def local_now(zone: tzinfo | None, now: datetime) -> datetime:
    return now.astimezone(zone) if zone is not None else now.astimezone()


def period_start(period: HistoryPeriod, now: datetime) -> datetime | None:
    """Start of the period containing ``now``, in the same zone as ``now``.

    Weeks start on Monday. Midnight is rebuilt from the wall-clock date so a
    daylight-saving change between midnight and now keeps the right offset.
    """
    if period == "all":
        return None
    day = now.date()
    if period == "week":
        day -= timedelta(days=now.weekday())
    elif period == "month":
        day = day.replace(day=1)
    midnight = datetime(day.year, day.month, day.day)
    if isinstance(now.tzinfo, ZoneInfo):
        return midnight.replace(tzinfo=now.tzinfo)
    return midnight.astimezone()


def session_value(seconds: int, hourly_rate: Decimal) -> Decimal:
    """Notional labour value of a session, to the penny."""
    return (Decimal(seconds) * Decimal(hourly_rate) / Decimal(3600)).quantize(
        CENTS, rounding=ROUND_HALF_UP
    )


def history_totals(sessions: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Session count, total seconds and total value of the listed sessions.

    The total value is the sum of the unrounded session values, rounded once.
    """
    count = 0
    seconds = 0
    value = Decimal(0)
    concurrent = False
    for session in sessions:
        count += 1
        seconds += int(session["total_seconds"])
        value += Decimal(session["total_seconds"]) * Decimal(session["hourly_rate"]) / 3600
        concurrent = concurrent or bool(session["concurrent"])
    return {
        "session_count": count,
        "total_seconds": seconds,
        "total_value": value.quantize(CENTS, rounding=ROUND_HALF_UP),
        "concurrent": concurrent,
    }


def history_csv(sessions: Iterable[Mapping[str, Any]], zone: tzinfo | None) -> str:
    """CSV of the sessions with dates and times in the given zone."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    writer.writerow(CSV_HEADER)
    for session in sessions:
        started = local_now(zone, session["started_at"])
        stopped = session["stopped_at"]
        reason = session["stop_reason"]
        writer.writerow(
            (
                started.strftime("%d %b"),
                started.strftime("%H:%M"),
                local_now(zone, stopped).strftime("%H:%M") if stopped else "—",
                session["total_seconds"],
                session["project"],
                session["work_type"],
                session["description"],
                reason.capitalize() if reason else "—",
                session["hourly_rate"],
            )
        )
    return buffer.getvalue()
