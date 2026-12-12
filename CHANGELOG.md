# Changelog

All notable changes to Studyn Anki Sync are documented in this file. The
project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.4.2] - 2026-12-12

### Fixed

- First sync now includes daily totals back to the oldest local review.
  Existing profiles catch up on their first successful sync after updating.
- Timezone changes and long offline periods can recover more than two years.
  Each upload covers at most 730 days. Interrupted uploads retry on the next sync.
- The add-on detects older history arriving from AnkiWeb after initial setup.

### Changed

- Retired `initial_sync_days` and `max_sync_days`. Regular syncs still default
  to 31 days. Only the latest four days include individual review times.
- Deploy the API with support for `historyOf` before distributing this version.

## [0.4.1] - 2026-10-08

### Fixed

- Reviews before 4am now belong to the current local calendar day in Studyn.
- Sync protocol v2 sends the OS timezone and the last four days of UTC review
  instants so Discord missions can count the guild's day and late syncs exactly.
- Upgrading or changing timezone rebuilds the supported history (up to 730 days).
- Snapshot collection timestamps and recovery bounds now match the API contract.

### Changed

- `day_starts_at_hour` is retained for compatibility but always resolves to 0.
- Daily totals and recent review times remain independent of interface language.

## [0.4.0] - 2026-08-13

### Added

- First-run connection guidance and a one-time reconnection prompt when a
  device authorization is revoked.
- Optional automatic installation of official GitHub releases, with strict
  asset validation, mandatory SHA-256 verification, and a restart notice.
- Manual update checks and update preferences in the **Tools > Studyn** menu.

### Fixed

- Invalid or revoked device tokens are cleared locally while preserving
  non-secret sync history, allowing the profile to connect again.
- Disconnecting succeeds locally when the server confirms that the token or
  device no longer exists.
- Structured API errors returned with HTTP 404 keep their specific message.

## [0.3.1] - 2026-08-11

### Changed

- Vendored the canonical locale contract from `@studyn/locales` 0.1.0 while
  keeping the add-on runtime independent of Node.js and npm.
- Centralized locale aliases and metadata without moving the add-on's
  product-specific translations out of this repository.

## [0.3.0] - 2026-08-11

### Added

- Safe diagnostic reports that can be copied from Anki without account tokens,
  device identifiers, profile names, card content, or URL credentials.
- Automatic checks for new GitHub releases, limited to once every 24 hours by
  default, with one notification per version.
- Continuous integration for pushes and pull requests across supported Python
  runtimes.
- SHA-256 checksum file attached to every GitHub release.
- Security reporting policy and multilingual project documentation.

### Changed

- Expanded the **Tools > Studyn** menu with **Copy diagnostics**.
- Added configurable update checks and check intervals.

## [0.2.0] - 2026-08-11

### Added

- Automatic interface language detection.
- Brazilian Portuguese (`pt-BR`), English (`en-US`), and Latin American Spanish
  (`es-419`) translations.
- Manual language override under **Tools > Studyn > Language**.

## [0.1.2] - 2026-08-10

### Added

- Initial public release.
- Browser-based Studyn account connection.
- Aggregate Anki review synchronization and global leaderboard support.
- Background synchronization, retry handling, status display, and local server
  configuration.
- Per-profile credential isolation and revocation.

[Unreleased]: https://github.com/Studyn-Apps/StudynAnkiPlugin/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/Studyn-Apps/StudynAnkiPlugin/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/Studyn-Apps/StudynAnkiPlugin/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/Studyn-Apps/StudynAnkiPlugin/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Studyn-Apps/StudynAnkiPlugin/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/Studyn-Apps/StudynAnkiPlugin/releases/tag/v0.1.2
