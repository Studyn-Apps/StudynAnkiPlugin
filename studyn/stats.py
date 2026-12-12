from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Optional, Sequence

from .models import DailyStats, StatsSnapshot
from .temporal import local_time_zone


def calculate_streak(study_days: Sequence[str], today: date) -> int:
    parsed_days = {date.fromisoformat(value) for value in study_days if value}
    anchor = today
    if anchor not in parsed_days:
        anchor -= timedelta(days=1)

    streak = 0
    while anchor in parsed_days:
        streak += 1
        anchor -= timedelta(days=1)
    return streak


def collect_snapshot(
    col: Any,
    days: int | None,
    day_starts_at_hour: int,
    now: Optional[datetime] = None,
    history_start: str | None = None,
) -> StatsSnapshot:
    if days is not None and days < 1:
        raise ValueError("days must be at least 1")
    if day_starts_at_hour < 0 or day_starts_at_hour > 23:
        raise ValueError("day_starts_at_hour must be between 0 and 23")

    local_now = now.astimezone() if now is not None else datetime.now().astimezone()
    last_day = local_now.date()
    timeline_end = int(local_now.timestamp() * 1000)

    # The streak already requires a scan of all review dates. Aggregate in
    # SQLite so even a full rebuild only loads one row per active day.
    rows = col.db.all(
        """
        SELECT date(id / 1000, 'unixepoch', 'localtime') AS study_day,
               COUNT(*), SUM(MAX(0, COALESCE(time, 0))),
               SUM(ease = 1), SUM(ease = 2), SUM(ease = 3), SUM(ease = 4)
        FROM revlog
        WHERE ease > 0 AND id <= ?
        GROUP BY study_day
        ORDER BY study_day
        """,
        timeline_end,
    )
    daily = [DailyStats(*row) for row in rows if row[0]]
    earliest = daily[0].date if daily else last_day.isoformat()
    # Old reviews can arrive from AnkiWeb after the profile's first sync.
    # Do not clear years of history if a temporarily empty collection opens.
    if days is None or (history_start and earliest < history_start):
        first_day = earliest
        if daily and history_start:
            # A timezone change can move the oldest review to the next day.
            first_day = min(first_day, history_start)
    else:
        first_day = (last_day - timedelta(days=days - 1)).isoformat()

    # Exact UTC instants let missions use the guild's day, independently of the
    # add-on's local calendar. Four days cover yesterday's claim window even
    # across the full -12h/+14h timezone spread. No card IDs/content are sent.
    timeline_start = timeline_end - 4 * 86_400_000
    timeline_rows = col.db.all(
        "SELECT id FROM revlog WHERE id >= ? AND id <= ? AND ease > 0 ORDER BY id ASC",
        timeline_start, timeline_end,
    )

    return StatsSnapshot(
        time_zone=local_time_zone(local_now),
        review_range_start_ms=timeline_start,
        review_range_end_ms=timeline_end,
        review_timestamps=sorted({int(row[0]) for row in timeline_rows}),
        history_start=earliest,
        range_start=first_day,
        range_end=last_day.isoformat(),
        days=[day for day in daily if day.date >= first_day],
        current_streak=calculate_streak([day.date for day in daily], last_day),
        lifetime_reviews=sum(day.reviews for day in daily),
        lifetime_review_time_ms=sum(day.review_time_ms for day in daily),
    )
