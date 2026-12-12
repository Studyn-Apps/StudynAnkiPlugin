import os
import time
import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from unittest.mock import patch

from studyn.stats import collect_snapshot
from studyn.temporal import local_time_zone
from test_stats import FakeCollection, SqliteDb


@contextmanager
def system_zone(name):
    try:
        with patch.dict(os.environ, {"TZ": name}):
            time.tzset()
            yield
    finally:
        time.tzset()


@unittest.skipUnless(hasattr(time, "tzset"), "OS timezone switching requires tzset")
class TimezoneTests(unittest.TestCase):
    def snapshot(self, now, reviews):
        db = SqliteDb()
        self.addCleanup(db.connection.close)
        db.connection.executemany("INSERT INTO revlog VALUES (?, ?, ?)", [
            (int(value.timestamp() * 1000), 3, 1000) for value in reviews
        ])
        return collect_snapshot(FakeCollection(db), 2, 4, now)

    def test_brazil_3am_is_today_even_with_legacy_rollover(self):
        with system_zone("America/Sao_Paulo"):
            reviewed = datetime(2026, 10, 8, 5, 30, tzinfo=timezone.utc)
            snapshot = self.snapshot(datetime(2026, 10, 8, 6, tzinfo=timezone.utc), [reviewed])
            self.assertEqual(snapshot.range_end, "2026-10-08")
            self.assertEqual(snapshot.days[0].date, "2026-10-08")
            self.assertEqual(snapshot.current_streak, 1)
            self.assertEqual(snapshot.time_zone, "America/Sao_Paulo")
            self.assertEqual(snapshot.review_timestamps, [int(reviewed.timestamp() * 1000)])

    def test_fractional_offset_and_date_line(self):
        reviewed = datetime(2026, 10, 8, 0, 0, tzinfo=timezone.utc)
        for zone, expected in [("Asia/Kathmandu", "2026-10-08"),
                               ("Pacific/Kiritimati", "2026-10-08"),
                               ("Pacific/Pago_Pago", "2026-10-07")]:
            with self.subTest(zone=zone), system_zone(zone):
                snapshot = self.snapshot(reviewed, [reviewed])
                self.assertEqual(snapshot.days[0].date, expected)
                self.assertEqual(snapshot.time_zone, zone)
                self.assertEqual(len(snapshot.review_timestamps), 1)

    def test_dst_repeated_hour_and_spring_jump(self):
        for reviews in [
            [datetime(2026, 11, 1, 5, 30, tzinfo=timezone.utc),
             datetime(2026, 11, 1, 6, 30, tzinfo=timezone.utc)],
            [datetime(2026, 3, 8, 6, 30, tzinfo=timezone.utc),
             datetime(2026, 3, 8, 7, 30, tzinfo=timezone.utc)],
        ]:
            with self.subTest(reviews=reviews), system_zone("America/New_York"):
                snapshot = self.snapshot(reviews[-1], reviews)
                self.assertEqual(len(snapshot.days), 1)
                self.assertEqual(snapshot.days[0].reviews, 2)
                self.assertEqual(len(snapshot.review_timestamps), 2)

    def test_offset_fallback_without_iana_database(self):
        with system_zone("Asia/Kathmandu"), patch("studyn.temporal.ZoneInfo", side_effect=ValueError):
            self.assertEqual(local_time_zone(), "+05:45")

    def test_undo_and_repeat_sync_send_absolute_instants(self):
        with system_zone("America/Sao_Paulo"):
            now = datetime(2026, 10, 8, 6, tzinfo=timezone.utc)
            reviewed = datetime(2026, 10, 8, 5, 30, tzinfo=timezone.utc)
            self.assertEqual(self.snapshot(now, [reviewed]).to_payload(), self.snapshot(now, [reviewed]).to_payload())
            self.assertEqual(self.snapshot(now, []).review_timestamps, [])
