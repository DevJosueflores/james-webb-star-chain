"""Command-line interface for James Webb Star Chain."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .ledger import Ledger


def _metadata(values: list[str]) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for value in values:
        if "=" not in value:
            raise argparse.ArgumentTypeError(f"metadata must use KEY=VALUE: {value}")
        key, item = value.split("=", 1)
        if not key:
            raise argparse.ArgumentTypeError(f"metadata key must not be empty: {value}")
        metadata[key] = item
    return metadata


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="james-webb-star-chain",
        description="Register and verify fingerprints of James Webb archive files.",
    )
    parser.add_argument(
        "--ledger",
        default="james-webb-star-chain.jsonl",
        help="path to the JSON Lines ledger (default: james-webb-star-chain.jsonl)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="register a file fingerprint")
    add.add_argument("file")
    add.add_argument("--asset-id", required=True)
    add.add_argument("--instrument")
    add.add_argument("--observed-at")
    add.add_argument("--source-url")
    add.add_argument("--replica", action="append", default=[])
    add.add_argument("--metadata", action="append", default=[], metavar="KEY=VALUE")

    subparsers.add_parser("verify", help="verify the complete hash chain")
    subparsers.add_parser("list", help="list registered assets")

    verify_file = subparsers.add_parser(
        "verify-file", help="check a local copy against its latest ledger record"
    )
    verify_file.add_argument("asset_id")
    verify_file.add_argument("file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ledger = Ledger(args.ledger)

    try:
        if args.command == "add":
            record = ledger.append_file(
                Path(args.file),
                asset_id=args.asset_id,
                instrument=args.instrument,
                observed_at=args.observed_at,
                source_url=args.source_url,
                replicas=args.replica,
                metadata=_metadata(args.metadata),
            )
            print(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True))
            return 0

        if args.command == "verify":
            result = ledger.verify()
            if result.ok:
                print(f"OK: {result.records} record(s), hash chain intact")
                return 0
            print(f"FAILED: {result.error}", file=sys.stderr)
            return 1

        if args.command == "list":
            for record in ledger.records():
                print(
                    f"{record['index']}\t{record['asset_id']}\t"
                    f"{record['sha256']}\t{record['file_name']}"
                )
            return 0

        if args.command == "verify-file":
            if ledger.verify_file(args.asset_id, args.file):
                print(f"OK: {args.file} matches {args.asset_id}")
                return 0
            print(f"MISMATCH: {args.file} does not match {args.asset_id}", file=sys.stderr)
            return 1
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
