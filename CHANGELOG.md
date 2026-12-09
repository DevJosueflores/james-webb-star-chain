# Changelog

## Unreleased

- `verify-file` now refuses to use a ledger whose hash chain is broken.
- Unicode line separators in record fields no longer make a ledger unreadable.
- Documented the limits of the hash chain in the security model.

## 0.1.0 — 2026-12-08

- Initial public MVP of James Webb Star Chain.
- Zero-dependency Python CLI for registering SHA-256 fingerprints of archive
  files.
- Append-only JSON Lines ledger with hash-chained records.
- Chain verification and local replica verification.
- Architecture documentation, contribution guide, examples, tests, and CI.
