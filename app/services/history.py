"""History of stopped work sessions for a period, with totals and CSV export."""

from __future__ import annotations

from datetime import datetime, timezone

from app.core.history import (
    HistoryPeriod,
    history_csv,
    history_totals,
    local_now,
    period_start,
    resolve_zone,
)
from app.data.database import Database
from app.services.sessions import SESSION_SELECT


class HistoryService:
    def __init__(self, database: Database) -> None:
        self.database = database

    def _sessions(self, start: datetime | None) -> list[dict]:
        filters = ["s.status = 'stopped'"]
        values: list[object] = []
        if start is not None:
            filters.append("s.started_at >= %s")
            values.append(start)
        return self.database.fetch_all(
            SESSION_SELECT + f" WHERE {' AND '.join(filters)} ORDER BY s.started_at DESC",
            tuple(values),
        )

    def history(self, period: HistoryPeriod, time_zone: str | None = None) -> dict:
        now = local_now(resolve_zone(time_zone), datetime.now(timezone.utc))
        start = period_start(period, now)
        sessions = self._sessions(start)
        return {
            "period": period,
            "range_start": start,
            "range_end": now,
            **history_totals(sessions),
            "sessions": sessions,
        }

    def export_csv(self, period: HistoryPeriod, time_zone: str | None = None) -> str:
        zone = resolve_zone(time_zone)
        start = period_start(period, local_now(zone, datetime.now(timezone.utc)))
        return history_csv(self._sessions(start), zone)
