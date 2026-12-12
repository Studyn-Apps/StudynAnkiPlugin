import unittest
import sqlite3
from datetime import datetime, timedelta

from studyn.stats import calculate_streak, collect_snapshot


def timestamp_ms(year: int, month: int, day: int, hour: int, minute: int = 0) -> int:
    value = datetime(year, month, day, hour, minute).astimezone()
    return int(value.timestamp() * 1000)


class FakeCollection:
    def __init__(self, db):
        self.db = db


class SqliteDb:
    def __init__(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute(
            "CREATE TABLE revlog (id INTEGER, ease INTEGER, time INTEGER)"
        )

    def all(self, query, *args):
        return self.connection.execute(query, args).fetchall()


class StatsTests(unittest.TestCase):
    def setUp(self):
        self.db = SqliteDb()
        self.addCleanup(self.db.connection.close)
        self.collection = FakeCollection(self.db)
        self.now = datetime(2026, 8, 10, 12).astimezone()

    def insert(self, rows):
        self.db.connection.executemany("INSERT INTO revlog VALUES (?, ?, ?)", rows)

    def test_reviews_before_legacy_boundary_are_in_calendar_day(self):
        self.insert([(timestamp_ms(2026, 8, 10, 3, 30), 1, 1000),
                     (timestamp_ms(2026, 8, 10, 4, 30), 3, 2000)])
        snapshot = collect_snapshot(self.collection, 2, 4, self.now)
        self.assertEqual([day.date for day in snapshot.days], ["2026-08-10"])
        self.assertEqual(snapshot.days[0].again_count, 1)
        self.assertEqual(snapshot.days[0].good_count, 1)

    def test_aggregation_counts_answers_and_time(self):
        self.insert([(timestamp_ms(2026, 8, 10, 7 + ease), ease, ease * 1000)
                     for ease in range(5)])
        day = collect_snapshot(self.collection, 1, 0, self.now).days[0]
        self.assertEqual(day.reviews, 4)
        self.assertEqual(day.review_time_ms, 10000)
        self.assertEqual(day.retention, 75.0)
        self.assertEqual((day.again_count, day.hard_count, day.good_count, day.easy_count),
                         (1, 1, 1, 1))

    def test_full_history_and_late_ankiweb_import(self):
        empty = collect_snapshot(self.collection, None, 0, self.now)
        self.assertEqual(empty.days, [])
        self.assertEqual(empty.range_start, empty.range_end)
        reopened = collect_snapshot(self.collection, 31, 0, self.now, "2014-01-01")
        self.assertEqual(reopened.range_start, "2026-07-11")
        ages = (0, 364, 365, 729, 730, 3000)
        self.insert([(int((self.now - timedelta(days=age)).timestamp() * 1000), 3, 1000)
                     for age in ages])
        full = collect_snapshot(self.collection, None, 0, self.now)
        self.assertEqual(full.range_start, (self.now.date() - timedelta(days=3000)).isoformat())
        self.assertEqual(len(full.days), 6)
        self.assertEqual(full.lifetime_reviews, 6)
        self.assertEqual(len(full.review_timestamps), 1)
        imported = collect_snapshot(self.collection, 31, 0, self.now, empty.history_start)
        self.assertEqual(imported, full)
        regular = collect_snapshot(self.collection, 31, 0, self.now, full.history_start)
        self.assertEqual(len(regular.days), 1)
        self.assertEqual(regular.lifetime_reviews, 6)
        self.assertEqual(regular.lifetime_review_time_ms, 6000)

    def test_streak_allows_today_to_be_empty(self) -> None:
        today = datetime(2026, 8, 10).date()
        days = [(today - timedelta(days=offset)).isoformat() for offset in (1, 2, 3)]
        self.assertEqual(calculate_streak(days, today), 3)

    def test_collect_snapshot_contains_no_card_content(self) -> None:
        self.insert([(timestamp_ms(2026, 8, day, 8), 3, 2500) for day in (9, 10)])
        snapshot = collect_snapshot(self.collection, 31, 4, self.now)
        payload = snapshot.to_payload()
        serialized = str(payload).lower()
        self.assertEqual(snapshot.current_streak, 2)
        self.assertEqual(snapshot.lifetime_reviews, 2)
        self.assertNotIn("card", serialized)
        self.assertNotIn("deck", serialized)
        self.assertNotIn("note", serialized)

    def test_collection_queries_execute_against_sqlite(self) -> None:
        self.db.connection.executemany(
            "INSERT INTO revlog (id, ease, time) VALUES (?, ?, ?)",
            [
                (timestamp_ms(2026, 8, 9, 8), 1, 1000),
                (timestamp_ms(2026, 8, 10, 8), 3, 2500),
            ],
        )
        snapshot = collect_snapshot(
            self.collection,
            days=2,
            day_starts_at_hour=4,
            now=datetime(2026, 8, 10, 12).astimezone(),
        )
        self.assertEqual(len(snapshot.days), 2)
        self.assertEqual(snapshot.lifetime_reviews, 2)
        self.assertEqual(snapshot.lifetime_review_time_ms, 3500)


if __name__ == "__main__":
    unittest.main()
