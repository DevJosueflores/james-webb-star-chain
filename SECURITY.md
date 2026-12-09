# Security

James Webb Star Chain is a provenance and preservation prototype. It is not a
replacement for official mission archives and does not claim affiliation with
NASA, ESA, CSA, or STScI.

## Reporting a vulnerability

Please open a GitHub issue for non-sensitive reports. For sensitive findings,
contact the maintainer through the GitHub profile before publishing details.

## Security model

- SHA-256 fingerprints detect changed bytes.
- Hash-chained records detect edits, deletion, or reordering inside a ledger.
- `verify-file` checks the whole chain first and refuses to use a broken ledger.
- The chain alone does not detect records removed from the end of a ledger, or a
  ledger rewritten with recomputed hashes. Keep the latest `record_hash` and
  record count somewhere independent and compare them when verifying.
- Replica locations are metadata, not proof of availability.
- Future signed custodian records and public DLT anchoring are required before
  treating a community ledger as a high-assurance public record.
