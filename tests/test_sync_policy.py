import unittest
from datetime import datetime, timezone

from studyn.config import AddonConfig
from studyn.sync_policy import effective_sync_days


class SyncPolicyTests(unittest.TestCase):
    def test_upgrade_rebuilds_history(self):
        config = AddonConfig.from_dict({"day_starts_at_hour": 4})
        self.assertEqual(effective_sync_days({"lastSyncAt": "2026-10-08T00:00:00Z"}, config), 730)
        self.assertEqual(config.day_starts_at_hour, 0)

    def test_first_sync_and_regular_sync(self):
        config = AddonConfig.from_dict({})
        self.assertEqual(effective_sync_days({}, config), 365)
        profile = {"lastSyncAt": "2026-10-08T00:00:00Z", "statsSchemaVersion": 2,
                   "statsTimeZone": "America/Sao_Paulo"}
        now = datetime(2026, 10, 8, 12, tzinfo=timezone.utc)
        self.assertEqual(effective_sync_days(profile, config, "America/Sao_Paulo", now), 31)
        self.assertEqual(effective_sync_days(profile, config, "Asia/Tokyo", now), 730)

    def test_range_never_exceeds_backend_limit(self):
        config = AddonConfig.from_dict({"initial_sync_days": 3650, "max_sync_days": 3650})
        self.assertEqual(config.initial_sync_days, 730)
        self.assertEqual(config.max_sync_days, 730)
