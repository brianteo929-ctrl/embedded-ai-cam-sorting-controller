"""Offline capture-audit checks; generated pixels are test fixtures only."""
from contextlib import redirect_stderr
import io
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/data"))
import audit_captures
import capture


class CaptureAuditTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "captures"
        output = io.BytesIO()
        Image.new("RGB", (320, 240), "red").save(output, format="JPEG")
        payload = output.getvalue()
        rows = []
        with capture.collection_lock(self.root):
            for image in (payload, payload[:2]+b"\xff\xfe\x00\x05tag"+payload[2:]):
                capture.save_capture(self.root, rows, image, label="paper", object_ids=["paper01"],
                                     session_id="session01", split="training")
        self.original = (self.root / "metadata.csv").read_bytes()

    def test_different_jpeg_bytes_with_same_pixels_are_flagged_without_mutation(self):
        report = audit_captures.audit(self.root, "session01")
        self.assertEqual(report["images"], 2)
        self.assertEqual(report["class_counts"], {"paper": 2})
        self.assertEqual(report["reviewed_images"], 0)
        self.assertEqual(report["exact_duplicate_groups"], [])
        self.assertEqual(len(report["decoded_duplicate_groups"]), 1)
        self.assertEqual(report["near_duplicate_pairs"][0]["hamming_distance"], 0)
        self.assertEqual(report, audit_captures.audit(self.root, "session01"))
        self.assertEqual((self.root / "metadata.csv").read_bytes(), self.original)
        self.assertFalse((self.root / ".capture.lock").exists())

    def test_checksum_failure_releases_collection_lock(self):
        next((self.root / "session01").glob("*.jpg")).write_bytes(b"broken")
        with self.assertRaisesRegex(capture.CaptureError, "checksum"):
            audit_captures.audit(self.root)
        self.assertFalse((self.root / ".capture.lock").exists())
        self.assertEqual((self.root / "metadata.csv").read_bytes(), self.original)

    def test_report_cannot_overwrite_capture_metadata(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
            audit_captures.main([str(self.root), "--output", str(self.root / "metadata.csv")])
        self.assertEqual(stopped.exception.code, 1)
        self.assertEqual((self.root / "metadata.csv").read_bytes(), self.original)


if __name__ == "__main__":
    unittest.main()
