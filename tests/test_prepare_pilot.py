"""Pilot exports preserve originals and cannot manufacture held-out evaluation data."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/data"))
import capture
import prepare_pilot


class PreparePilotTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "captures"
        self.output = Path(temporary.name) / "export"
        rows = []
        with capture.collection_lock(self.root):
            for label, color, ids in (("background", "red", []), ("paper", "green", ["paper01"]),
                                      ("unknown", "blue", ["cup01"]),
                                      ("multiple_items", "yellow", ["paper01", "cup01"])):
                buffer = io.BytesIO()
                Image.new("RGB", (320, 240), color).save(buffer, format="JPEG")
                capture.save_capture(self.root, rows, buffer.getvalue(), label=label,
                                     object_ids=ids, session_id="session01", split="training")
        self.original = (self.root / "metadata.csv").read_bytes()

    def test_preserves_bytes_labels_review_and_training_assignment(self):
        report = prepare_pilot.prepare(self.root, "session01", self.output)
        self.assertEqual(report["split_counts"], {"training": 4, "validation": 0, "test": 0})
        self.assertFalse(report["deployment_accepted"])
        entries = json.loads((self.output / "info.labels").read_text())["files"]
        for item in entries:
            self.assertEqual(item["category"], "training")
            self.assertEqual(item["metadata"]["source_reviewed"], "false")
            self.assertEqual(item["metadata"]["purpose"], "pipeline_pilot_only")
            self.assertEqual((self.output / item["path"]).read_bytes(),
                             (self.root / "session01" / item["path"]).read_bytes())
        self.assertEqual((self.root / "metadata.csv").read_bytes(), self.original)
        self.assertFalse((self.root / ".capture.lock").exists())
        with self.assertRaisesRegex(capture.CaptureError, "already exists"):
            prepare_pilot.prepare(self.root, "session01", self.output)

    def test_held_out_data_cannot_be_reassigned(self):
        rows = list(csv.DictReader(io.StringIO(self.original.decode())))
        for row in rows:
            row["split"] = "test"
        with (self.root / "metadata.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, capture.FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(capture.CaptureError, "training-only"):
            prepare_pilot.prepare(self.root, "session01", self.output)
        self.assertFalse(self.output.exists())

    def test_corrupt_image_and_capture_output_are_rejected(self):
        with self.assertRaisesRegex(capture.CaptureError, "separate"):
            prepare_pilot.prepare(self.root, "session01", self.root / "export")
        next((self.root / "session01").glob("*.jpg")).write_bytes(b"broken")
        with self.assertRaisesRegex(capture.CaptureError, "checksum"):
            prepare_pilot.prepare(self.root, "session01", self.output)
        self.assertFalse(self.output.exists())
        self.assertFalse((self.root / ".capture.lock").exists())


if __name__ == "__main__":
    unittest.main()
