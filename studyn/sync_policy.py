from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .config import AddonConfig
from .temporal import local_time_zone
from .version import SCHEMA_VERSION


def effective_sync_days(
    profile: dict[str, Any], config: AddonConfig,
    time_zone: str | None = None, now: datetime | None = None,
) -> int:
    last_sync = profile.get("lastSyncAt")
    if not last_sync:
        return config.initial_sync_days
    if (profile.get("statsSchemaVersion") != SCHEMA_VERSION
            or profile.get("statsTimeZone") != (time_zone or local_time_zone())):
        # Rebuild the full supported history after upgrading or changing zones.
        return config.max_sync_days
    try:
        parsed = datetime.fromisoformat(str(last_sync).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        offline_days = max(0, ((now or datetime.now(timezone.utc)) - parsed).days + 2)
    except (TypeError, ValueError):
        offline_days = config.sync_days
    return min(config.max_sync_days, max(config.sync_days, offline_days))
