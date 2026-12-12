# Studyn - Anki Sync

- `api_base_url`: Studyn API address. It can also be changed through **Tools >
  Studyn > Configure server**. Plain HTTP is accepted only for `localhost` and
  `127.0.0.1`.
- `language`: interface language. Use `auto` to follow the computer locale, or
  set `pt-BR`, `en-US`, or `es-419` to override it manually. Restart Anki after
  changing this value. The same setting is available through **Tools > Studyn >
  Language**.
- `automatic_sync`: enables automatic synchronization.
- `automatic_updates`: when `true`, installs verified releases from the
  official GitHub repository. It is disabled by default and can be changed
  through **Tools > Studyn > Automatic updates**. Restart Anki after an update.
- `check_for_updates`: checks the official GitHub repository for new releases
  and displays a notification when one is available. It must remain enabled
  for automatic installation checks to run.
- `day_starts_at_hour`: legacy option, ignored since 0.4.1. Studyn days always
  begin at local midnight, independently of Anki’s study-day rollover.
- `initial_sync_days` and `max_sync_days`: retired in 0.4.2. Old values are
  ignored. The first sync and timezone changes rebuild all available daily
  totals in batches of up to 730 days each.
- `request_timeout_seconds`: timeout for HTTPS requests.
- `sync_days`: range resent during regular syncs.
- `sync_debounce_seconds`: idle time after a review before syncing.
- `sync_every_reviews`: forces a sync after this number of reviews.
- `update_check_interval_hours`: minimum number of hours between GitHub release
  checks, from 1 to 168. The default is 24.

Access tokens are not stored in this file. They remain local in
`user_files/credentials.json` and must not be copied or shared.
