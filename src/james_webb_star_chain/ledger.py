"""Hash-chained provenance ledger for scientific archive records.

The ledger stores fingerprints and metadata, not the scientific files
themselves. Large files stay in replicated archives; this module proves
which exact bytes were registered and whether a later copy still matches.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

GENESIS_HASH = "0" * 64
SCHEMA = "james-webb-star-chain/record/v1"


def canonical_json(value: Any) -> str:
    """Return deterministic JSON for hashing and storage."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> tuple[str, int]:
    """Hash a file by streaming it, returning (hex digest, size in bytes)."""
    digest = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def record_hash(record: dict[str, Any]) -> str:
    """Hash a record without its own ``record_hash`` field."""
    payload = {key: value for key, value in record.items() if key != "record_hash"}
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Verification:
    ok: bool
    records: int
    error: str | None = None


class Ledger:
    """Append-only JSON Lines ledger with a SHA-256 hash chain."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        # Not splitlines(): it also splits on characters such as U+2028, which
        # canonical_json() leaves unescaped inside strings.
        for line_number, line in enumerate(
            self.path.read_text(encoding="utf-8").split("\n"), start=1
        ):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSON on ledger line {line_number}: {exc}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"ledger line {line_number} is not a JSON object")
            records.append(record)
        return records

    def append_file(
        self,
        file_path: str | Path,
        *,
        asset_id: str,
        instrument: str | None = None,
        observed_at: str | None = None,
        source_url: str | None = None,
        replicas: Iterable[str] = (),
        metadata: dict[str, Any] | None = None,
        registered_at: str | None = None,
    ) -> dict[str, Any]:
        """Register one file fingerprint as the next ledger record."""
        if not asset_id.strip():
            raise ValueError("asset_id must not be empty")

        existing = self.records()
        verification = self.verify_records(existing)
        if not verification.ok:
            raise ValueError(f"refusing to append to a broken ledger: {verification.error}")

        file_path = Path(file_path)
        digest, size = sha256_file(file_path)
        record: dict[str, Any] = {
            "schema": SCHEMA,
            "index": len(existing),
            "asset_id": asset_id,
            "file_name": file_path.name,
            "sha256": digest,
            "size_bytes": size,
            "instrument": instrument,
            "observed_at": observed_at,
            "source_url": source_url,
            "replicas": sorted(set(replicas)),
            "metadata": metadata or {},
            "registered_at": registered_at
            or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "previous_hash": existing[-1]["record_hash"] if existing else GENESIS_HASH,
        }
        record["record_hash"] = record_hash(record)

        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(canonical_json(record) + "\n")
        return record

    @staticmethod
    def verify_records(records: list[dict[str, Any]]) -> Verification:
        previous_hash = GENESIS_HASH
        for expected_index, record in enumerate(records):
            if record.get("schema") != SCHEMA:
                return Verification(False, len(records), f"record {expected_index}: unknown schema")
            if record.get("index") != expected_index:
                return Verification(False, len(records), f"record {expected_index}: wrong index")
            if record.get("previous_hash") != previous_hash:
                return Verification(
                    False, len(records), f"record {expected_index}: broken previous_hash link"
                )
            if record.get("record_hash") != record_hash(record):
                return Verification(
                    False, len(records), f"record {expected_index}: record_hash mismatch"
                )
            previous_hash = record["record_hash"]
        return Verification(True, len(records))

    def verify(self) -> Verification:
        try:
            return self.verify_records(self.records())
        except ValueError as exc:
            return Verification(False, 0, str(exc))

    def verify_file(self, asset_id: str, file_path: str | Path) -> bool:
        """Return True when a local copy matches the latest record for an asset.

        Raises ValueError when the hash chain is broken, because a tampered
        record cannot vouch for any file.
        """
        records = self.records()
        verification = self.verify_records(records)
        if not verification.ok:
            raise ValueError(f"refusing to trust a broken ledger: {verification.error}")

        matches = [r for r in records if r.get("asset_id") == asset_id]
        if not matches:
            raise KeyError(f"asset not found in ledger: {asset_id}")
        digest, size = sha256_file(file_path)
        latest = matches[-1]
        return digest == latest.get("sha256") and size == latest.get("size_bytes")
