import unittest
from datetime import datetime, timezone

from studyn.config import AddonConfig
from studyn.sync_policy import effective_sync_days


class SyncPolicyTests(unittest.TestCase):
    def setUp(self):
        self.config = AddonConfig.from_dict({
            "day_starts_at_hour": 4, "initial_sync_days": 365, "max_sync_days": 730,
        })
        self.zone = "America/Sao_Paulo"
        self.now = datetime(2026, 10, 8, 12, tzinfo=timezone.utc)
        self.profile = {"lastSyncAt": "2026-10-08T00:00:00Z", "statsSchemaVersion": 2,
                        "statsTimeZone": self.zone}

    def test_new_and_pre_fix_profiles_rebuild_even_with_legacy_config(self):
        for profile in [{}, self.profile, {"lastSyncAt": self.now.isoformat()}]:
            self.assertIsNone(effective_sync_days(profile, self.config, self.zone, self.now))
        self.assertEqual(self.config.day_starts_at_hour, 0)

    def test_regular_sync_and_zone_change(self):
        self.profile["historyStart"] = "2018-10-08"
        self.assertEqual(effective_sync_days(self.profile, self.config, self.zone, self.now), 31)
        self.assertIsNone(effective_sync_days(self.profile, self.config, "Asia/Tokyo", self.now))

    def test_long_offline_recovery_is_not_truncated(self):
        self.profile.update(historyStart="2018-10-08", lastSyncAt="2022-10-08T12:00:00Z")
        self.assertEqual(effective_sync_days(self.profile, self.config, self.zone, self.now), 1463)
