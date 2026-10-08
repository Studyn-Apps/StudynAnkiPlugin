from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def local_time_zone(now: datetime | None = None) -> str:
    """Use the OS zone independently of UI language; fall back to its UTC offset.

    Windows installations without an IANA database still send an unambiguous
    offset. Local review dates always use OS rules, including historical DST.
    """
    local_now = (now or datetime.now().astimezone()).astimezone()
    candidates = [os.environ.get("TZ", "").lstrip(":")]
    try:
        target = str(Path("/etc/localtime").resolve())
        if "/zoneinfo/" in target:
            candidates.append(target.split("/zoneinfo/", 1)[1])
        candidates.append(Path("/etc/timezone").read_text().strip())
    except OSError:
        pass
    for candidate in candidates:
        try:
            zone = ZoneInfo(candidate)
            # Ignore stale configuration that disagrees with the active OS zone.
            if local_now.astimezone(zone).utcoffset() == local_now.utcoffset():
                return candidate
        except (ValueError, ZoneInfoNotFoundError):
            continue
    offset = local_now.strftime("%z")
    return f"{offset[:3]}:{offset[3:]}"
