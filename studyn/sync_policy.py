from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .config import AddonConfig
from .temporal import local_time_zone
from .version import SCHEMA_VERSION


def effective_sync_days(
    profile: dict[str, Any], config: AddonConfig,
    time_zone: str | None = None, now: datetime | None = None,
) -> int | None:
    """None requests full history, including the first sync after 0.4.1."""
    last_sync = profile.get("lastSyncAt")
    if (not last_sync or not profile.get("historyStart")
            or profile.get("statsSchemaVersion") != SCHEMA_VERSION
            or profile.get("statsTimeZone") != (time_zone or local_time_zone())):
        return None
    try:
        parsed = datetime.fromisoformat(str(last_sync).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        offline_days = ((now or datetime.now(timezone.utc)) - parsed).days + 2
    except (TypeError, ValueError):
        return None
    return max(config.sync_days, offline_days)
