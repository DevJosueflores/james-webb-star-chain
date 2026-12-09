# James Webb Star Chain architecture

## Mission

Build a community-maintained preservation layer for public James Webb Space
Telescope records so that transmitted scientific data remains recoverable and
verifiable even if one archive or copy fails.

## Design principles

1. **Do not store bulk science data on-chain.** Store fingerprints,
   provenance, and replica references in the ledger.
2. **Anyone can verify.** Verification must work offline from a file and a
   published ledger snapshot.
3. **Replication before rhetoric.** A hash without surviving replicas proves
   loss; it does not prevent it.
4. **Respect archive rights and provenance.** Record the source archive and
   processing version for every asset.
5. **No false affiliation.** The project must never imply NASA, ESA, CSA, or
   STScI endorsement without a real partnership.

## Layers

### 1. Ingestion

Workers read public archive manifests or files, stream-hash each product, and
extract stable metadata: asset identifier, instrument, observation time,
program, processing version, source URL, size, and SHA-256 digest.

### 2. Replicated storage

Files are mirrored to independent storage locations. Future adapters can
target institutional archives, S3-compatible object storage, IPFS, Filecoin,
or community mirrors. Every replica location is recorded separately from the
file fingerprint.

### 3. Provenance ledger

The MVP uses append-only JSON Lines. Each record contains the previous record
hash, forming a tamper-evident chain. Later versions should batch records
into Merkle trees and anchor each root to a public blockchain/DLT. Anchoring
only the root keeps cost bounded while preserving public verifiability.

### 4. Custodian signatures

Archive operators and community mirrors sign statements such as “we hold this
asset with this digest.” Signatures turn replica claims into accountable
records and make silent disappearance visible.

### 5. Verification and recovery

A user downloads a file from any replica, hashes it locally, and compares the
digest with the ledger. If one replica is unavailable or corrupted, another
replica can be tried without trusting it blindly.

## Threat model

James Webb Star Chain is designed to detect:

- accidental corruption of a stored file;
- silent replacement or alteration of an archive copy;
- ledger record tampering after publication;
- disappearance of a claimed replica;
- confusion between processing versions of the same observation.

It cannot:

- recover observations never transmitted to Earth;
- force a custodian to keep storing data;
- prove that the original archive metadata was scientifically correct;
- replace the mission archives or their calibration pipelines.

## MVP boundary

Version 0.1.0 deliberately proves the smallest useful core: deterministic
records, streaming SHA-256, hash-chain verification, and file verification.
Network replication, signatures, Merkle anchoring, and a public explorer are
separate milestones rather than unfinished claims in the MVP.
