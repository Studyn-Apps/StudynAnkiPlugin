# Studyn Anki Sync API contract — schema v2

Default base URL: `https://studyn.org/api/v1/anki`

All responses use JSON. Device tokens are opaque and must only be stored as
hashes by the server.

## Start device authorization

`POST /device-authorizations`

```json
{
  "deviceName": "DESKTOP-ABC",
  "addonVersion": "0.4.2",
  "ankiVersion": "25.09.4"
}
```

`201` response:

```json
{
  "deviceCode": "opaque-device-code",
  "userCode": "ABCD-EFGH",
  "verificationUri": "https://studyn.org/anki/connect",
  "verificationUriComplete": "https://studyn.org/anki/connect?code=ABCD-EFGH",
  "expiresIn": 600,
  "interval": 5
}
```

## Exchange the device code

`POST /token`

```json
{ "deviceCode": "opaque-device-code" }
```

While authorization is pending, return `400`:

```json
{ "error": "authorization_pending" }
```

After approval, return `200`:

```json
{
  "accessToken": "opaque-256-bit-token",
  "deviceId": "device-id",
  "displayName": "Studyn User"
}
```

The add-on also recognizes `slow_down`, `expired_token`, and `access_denied`.

## Synchronize

`POST /sync`

Header: `Authorization: Bearer <accessToken>`

```json
{
  "schemaVersion": 2,
  "syncId": "UUID",
  "collectedAt": "2026-08-10T22:00:00+00:00",
  "dayStartsAtHour": 0,
  "timeZone": "America/Sao_Paulo",
  "reviewTimeline": {
    "start": 1786053600000,
    "end": 1786399200000,
    "reviews": [1786390000000]
  },
  "addonVersion": "0.4.2",
  "ankiVersion": "25.09.4",
  "range": {
    "start": "2026-07-11",
    "end": "2026-08-10"
  },
  "days": [
    {
      "date": "2026-08-10",
      "reviews": 214,
      "reviewTimeMs": 7340000,
      "againCount": 22,
      "hardCount": 31,
      "goodCount": 149,
      "easyCount": 12
    }
  ],
  "summary": {
    "currentStreak": 18,
    "lifetimeReviews": 48120,
    "lifetimeReviewTimeMs": 918200000
  }
}
```

The user is always derived from the token. `syncId` must have a unique index per
device or user. The range is authoritative: user records within the range that
are absent from `days` must be removed.

Version 2 uses calendar dates at midnight in the computer's timezone, regardless
of Anki's rollover setting or interface language. `timeZone` is an IANA name
when available, or an explicit UTC offset such as `+05:45`. Daily dates follow
the OS's historical DST rules even when only an offset can be sent.

`reviewTimeline` is an authoritative snapshot of exact UTC review instants
(milliseconds since Unix epoch) for the last four days. Its sorted, unique
`reviews` contain no card/note IDs or content. Empty arrays clear undone reviews.
The backend stores one snapshot per user with a seven-day TTL. Missions count
instants in `[startsAt, expiresAt)` using the persisted guild day, including late
syncs during the claim window. UI language does not affect these boundaries.

`collectedAt` is the snapshot collection instant, with an explicit UTC offset;
the timeline ends at that same instant and timestamps cannot exceed it. A maximum of 100,000 recent review instants
keeps the payload within the existing 2 MiB request limit.

The backend still accepts version 1 for users who have not upgraded. Once a
profile has version 2 data, version 1 and older/equal snapshots are ignored
(`acceptedDays: 0`, `ignored: true`) so they cannot replace corrected calendar totals.

### Historical batches since 0.4.2

Deploy the server update before distributing 0.4.2. The first sync, the upgrade
from earlier versions and timezone changes rebuild daily totals from the oldest
local review. Regular syncs cover 31 days by default and expand after time offline.

The latest batch follows the v2 example above. If more than 730 days are needed,
the add-on sends consecutive older ranges, newest first. Each request covers up
to 730 calendar days, including empty dates. Each older batch uses a new UUID
for `syncId`, sets `historyOf` to the latest batch's UUID, keeps its `collectedAt`,
`timeZone` and summary, and omits `reviewTimeline`. Its last date must be at
least 730 days before the local collection day.

The server verifies the parent receipt against the current device and profile.
A superseded or missing parent returns `409 stale_history`. Historical batches
replace only the daily totals within their own range. They leave the profile,
device summary and mission timeline unchanged. The client records completion
only after every batch is accepted. It retries incomplete history on the next sync.

`200` response:

```json
{
  "acceptedDays": 24,
  "syncedAt": "2026-08-10T22:00:02+00:00"
}
```

## Revoke a device

`DELETE /devices/:deviceId`

Header: `Authorization: Bearer <accessToken>`

Return `200` or `204`. The token must stop working immediately.

## Recommended limits

- 730 days per request;
- 10 syncs per minute per device;
- 2 MiB per payload;
- `dayStartsAtHour` must be 0 for version 2 (0–23 for legacy version 1);
- non-negative integer counters;
- HTTPS required outside the local development environment.
