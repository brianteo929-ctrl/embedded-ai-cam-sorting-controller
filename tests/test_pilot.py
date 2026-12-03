"""Offline pilot orchestration tests; generated fixtures are never training data."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/data"))
import capture
import pilot


def jpeg(index):
    buffer = io.BytesIO()
    Image.new("RGB", (320, 240), (index*17, 40, 90)).save(buffer, format="JPEG")
    return buffer.getvalue()


class PilotTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.args = (self.root, "session01", "paper01", "unknown01", "http://127.0.0.1/capture")

    def run_pilot(self, answers=None):
        answers = iter([""]*12 if answers is None else answers)
        with redirect_stdout(io.StringIO()):
            return pilot.run(*self.args, prompt=lambda _: next(answers))

    def test_complete_labels_original_bytes_and_no_review_claim(self):
        images = [jpeg(i) for i in range(12)]
        with patch.object(capture, "download", side_effect=images) as request:
            self.assertEqual(self.run_pilot(), 0)
        self.assertEqual(request.call_count, 12)
        rows = capture.load_rows(self.root)
        self.assertEqual([r["label"] for r in rows], [label for label, _ in pilot.SCENES for _ in range(3)])
        self.assertEqual([r["object_ids"] for r in rows], [""]*3 + ["paper01"]*3 + ["unknown01"]*3 + ["paper01;unknown01"]*3)
        self.assertTrue(all(r["reviewed"] == "false" and r["split"] == "training" for r in rows))
        self.assertEqual([(self.root/r["path"]).read_bytes() for r in rows], images)
        self.assertFalse((self.root / ".capture.lock").exists())
        with patch.object(capture, "download") as request:
            self.assertEqual(self.run_pilot([]), 0)
            request.assert_not_called()

    def test_operator_stop_and_resume(self):
        with patch.object(capture, "download", return_value=jpeg(0)):
            self.assertEqual(self.run_pilot(["", "q"]), 130)
        self.assertEqual(len(capture.load_rows(self.root)), 1)
        self.assertFalse((self.root / ".capture.lock").exists())
        with patch.object(capture, "download", side_effect=[jpeg(i) for i in range(1, 12)]) as request:
            self.assertEqual(self.run_pilot([""]*11), 0)
            self.assertEqual(request.call_count, 11)

    def test_duplicate_attempts_are_bounded(self):
        with patch.object(capture, "download", return_value=jpeg(0)) as request:
            self.assertEqual(self.run_pilot(), 2)
            self.assertEqual(request.call_count, 12)
        self.assertEqual(len(capture.load_rows(self.root)), 1)

    def test_bad_image_and_transport_failure_stop_without_retry(self):
        for error in (capture.CaptureError("offline"), b"not a jpeg"):
            with self.subTest(error=type(error).__name__):
                kwargs = {"side_effect": error} if isinstance(error, Exception) else {"return_value": error}
                with patch.object(capture, "download", **kwargs) as request:
                    with self.assertRaises(capture.CaptureError):
                        self.run_pilot([""])
                    self.assertEqual(request.call_count, 1)
                self.assertFalse((self.root / ".capture.lock").exists())
                self.assertFalse((self.root / "metadata.csv").exists())

    def test_conflicting_session_or_split_fails_before_request(self):
        with capture.collection_lock(self.root):
            capture.save_capture(self.root, [], jpeg(0), label="paper", object_ids=["paper01"],
                                 session_id="validation01", split="validation")
        with patch.object(capture, "download") as request:
            with self.assertRaisesRegex(capture.CaptureError, "another split"):
                self.run_pilot([])
            request.assert_not_called()

    def test_keyboard_interrupt_keeps_committed_rows(self):
        with patch.object(capture, "download", side_effect=[jpeg(0), KeyboardInterrupt()]):
            with self.assertRaises(KeyboardInterrupt):
                self.run_pilot(["", ""])
        self.assertEqual(len(capture.load_rows(self.root)), 1)
        self.assertFalse((self.root / ".capture.lock").exists())


if __name__ == "__main__":
    unittest.main()
