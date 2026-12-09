import json
import tempfile
import unittest
from pathlib import Path

from james_webb_star_chain import Ledger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ledger = Ledger(self.root / "ledger.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def make_file(self, name="observation.fits", content=b"webb-data"):
        path = self.root / name
        path.write_bytes(content)
        return path

    def test_append_and_verify_chain(self):
        first = self.ledger.append_file(
            self.make_file(), asset_id="jwst-example-001", instrument="NIRCam"
        )
        second = self.ledger.append_file(
            self.make_file("spectrum.fits", b"spectrum"), asset_id="jwst-example-002"
        )

        self.assertEqual(first["index"], 0)
        self.assertEqual(second["previous_hash"], first["record_hash"])
        self.assertTrue(self.ledger.verify().ok)
        self.assertEqual(self.ledger.verify().records, 2)

    def test_verify_file_detects_changed_copy(self):
        path = self.make_file()
        self.ledger.append_file(path, asset_id="jwst-example-001")
        self.assertTrue(self.ledger.verify_file("jwst-example-001", path))

        path.write_bytes(b"changed")
        self.assertFalse(self.ledger.verify_file("jwst-example-001", path))

    def test_tampered_record_breaks_chain(self):
        self.ledger.append_file(self.make_file(), asset_id="jwst-example-001")
        record = json.loads(self.ledger.path.read_text(encoding="utf-8"))
        record["instrument"] = "tampered"
        self.ledger.path.write_text(json.dumps(record) + "\n", encoding="utf-8")

        result = self.ledger.verify()
        self.assertFalse(result.ok)
        self.assertIn("record_hash mismatch", result.error)

    def test_refuses_to_append_to_broken_ledger(self):
        self.ledger.append_file(self.make_file(), asset_id="jwst-example-001")
        record = json.loads(self.ledger.path.read_text(encoding="utf-8"))
        record["asset_id"] = "tampered"
        self.ledger.path.write_text(json.dumps(record) + "\n", encoding="utf-8")

        with self.assertRaises(ValueError):
            self.ledger.append_file(self.make_file("next.fits"), asset_id="jwst-example-002")


if __name__ == "__main__":
    unittest.main()
