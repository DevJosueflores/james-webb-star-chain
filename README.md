# James Webb Star Chain

[![Tests](https://github.com/DevJosueflores/james-webb-star-chain/actions/workflows/tests.yml/badge.svg)](https://github.com/DevJosueflores/james-webb-star-chain/actions/workflows/tests.yml)

**Preserve the record. Prove the bytes. Keep science recoverable.**

![James Webb Star Chain capture-to-preservation loop](docs/architecture-loop-centered.gif)

![James Webb Star Chain recovery and community loop](docs/recovery-loop.gif)

![James Webb Star Chain community contribution loop](docs/community-loop.gif)

James Webb Star Chain is an open-source prototype for decentralized preservation and
provenance of James Webb Space Telescope archive files. It registers a
cryptographic fingerprint and scientific metadata for each file in an
append-only, hash-chained ledger, while the large scientific files remain in
replicated archives.

The goal is simple: if an archive, server, or copy fails, the community can
recover another replica and prove that it is byte-for-byte the registered
record.

> James Webb Star Chain is an independent community project. It is not affiliated with
> or endorsed by NASA, ESA, CSA, or STScI.

## Why not put the images directly on a blockchain?

Scientific archive files are large and numerous. Storing every byte on-chain
would be slow and expensive. James Webb Star Chain separates the two jobs:

- **Replicated storage** keeps the actual FITS files, images, spectra, and
  calibration products available in multiple places.
- **The ledger** stores SHA-256 fingerprints, metadata, replica locations,
  and provenance history so any recovered copy can be verified.

A ledger cannot recover data that was never transmitted from the telescope.
It protects transmitted records against silent alteration, loss of a single
archive, and uncertainty about which copy is authentic.

## What works today

Version 0.1.0 is a zero-dependency Python CLI that can:

- stream-hash large files with SHA-256;
- append records to a JSON Lines ledger;
- link every record to the previous record hash;
- verify the complete chain and detect tampering;
- verify whether a local file still matches its registered fingerprint;
- record instrument, observation time, source URL, replicas, and metadata.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

james-webb-star-chain --ledger examples/ledger.jsonl add observation.fits \
  --asset-id jwst-example-001 \
  --instrument NIRCam \
  --source-url https://example.org/observation.fits \
  --replica ipfs://example \
  --metadata program=example

james-webb-star-chain --ledger examples/ledger.jsonl verify
james-webb-star-chain --ledger examples/ledger.jsonl list
james-webb-star-chain --ledger examples/ledger.jsonl verify-file \
  jwst-example-001 observation.fits
```

Without installing:

```bash
PYTHONPATH=src python3 -m james_webb_star_chain --help
```

## Architecture

The visual skeleton above is also available as an editable
[SVG source](docs/architecture.svg).

```text
JWST public archive
        |
        v
Ingestion worker ----> replicated file storage (archives / IPFS / mirrors)
        |
        +-----------> SHA-256 + metadata + replica locations
                                  |
                                  v
                         hash-chained ledger
                                  |
                                  v
                    public verification by anyone
```

The local JSONL chain in this MVP is the first step. The roadmap anchors
periodic Merkle roots to a public blockchain/DLT, adds signed custodian
records, replica health checks, and community mirror nodes. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md).

## Roadmap

1. **MVP:** local hash-chained provenance ledger and verification CLI.
2. **Public data pilot:** ingest a small, clearly licensed set of public JWST
   products and publish the resulting manifest.
3. **Replication:** content-addressed storage and independent community
   mirrors with health checks.
4. **Anchoring:** periodic Merkle-root anchoring to a public DLT.
5. **Custodians:** signed records, transparent governance, and archive
   partnerships.
6. **Explorer:** search observations and verify a downloaded file in the
   browser or CLI.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT. Scientific data remains subject to the terms of its original archive and
mission partners.
