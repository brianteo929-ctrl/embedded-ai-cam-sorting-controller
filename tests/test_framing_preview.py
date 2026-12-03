"""Offline GUI checks with a fake camera diagnostic; no board requests."""
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import tkinter as tk
import unittest
from unittest.mock import Mock, patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/data"))
import framing_preview


class FramingPreviewTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"GUI display unavailable: {error}")
        self.root.withdraw()
        def close_root():
            try:
                self.root.destroy()
            except tk.TclError:
                pass
        self.addCleanup(close_root)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        buffer = io.BytesIO()
        Image.new("RGB", (320, 240), "red").save(buffer, format="JPEG")
        self.payload = buffer.getvalue()
        self.reference = self.folder / "reference.jpg"
        self.reference.write_bytes(self.payload)

    def pump(self, app):
        deadline = time.monotonic()+3
        while app.busy and time.monotonic() < deadline:
            self.root.update()
            time.sleep(.01)
        self.assertFalse(app.busy, "GUI did not receive bounded worker result")

    def test_reference_does_not_request_camera_and_guide_matches_square_crop(self):
        runner = Mock()
        app = framing_preview.FramingPreview(self.root, self.folder, self.reference, runner)
        self.root.update()
        runner.assert_not_called()
        self.assertIn("Saved reference", app.caption.cget("text"))
        rectangle = app.canvas.coords(app.canvas.find_all()[-1])
        self.assertEqual(rectangle, [app.width/8, 1, app.width*7/8, app.height-1])
        self.assertEqual(self.reference.read_bytes(), self.payload)

    def test_single_inflight_request_finish_guard_and_saved_result(self):
        release = threading.Event()
        self.addCleanup(release.set)

        def run(output, **_):
            release.wait(2)
            output.mkdir()
            (output / "report.json").write_text(json.dumps({"result": "passed"}))
            (output / "snapshot.jpg").write_bytes(self.payload)
            return 0

        runner = Mock(side_effect=run)
        app = framing_preview.FramingPreview(self.root, self.folder, runner=runner)
        app.take_snapshot()
        app.take_snapshot()
        app.close()
        self.assertTrue(self.root.winfo_exists())
        self.assertTrue(app.take.instate(["disabled"]))
        release.set()
        self.pump(app)
        runner.assert_called_once()
        self.assertTrue((app.last_output / "snapshot.jpg").exists())
        self.assertTrue(app.take.instate(["!disabled"]))
        self.assertIn("Camera snapshot saved", app.caption.cget("text"))

    def test_failure_labels_previous_image_and_never_retries(self):
        def run(output, **_):
            output.mkdir()
            (output / "report.json").write_text(json.dumps({"result": "failed", "error": "Camera offline"}))
            return 1

        runner = Mock(side_effect=run)
        app = framing_preview.FramingPreview(self.root, self.folder, self.reference, runner)
        previous = app.photo
        app.take_snapshot()
        self.pump(app)
        self.root.update()
        runner.assert_called_once()
        self.assertIs(app.photo, previous)
        self.assertIn("earlier snapshot", app.caption.cget("text"))
        self.assertIn("Camera offline", app.status.cget("text"))
        self.assertIsNone(app.last_output)

    def test_normal_window_exit_releases_collection_lock(self):
        lock = self.folder / "captures/.capture.lock"

        def close_on_loop(root, *_):
            self.assertTrue(lock.exists())
            root.update_idletasks()
            root.after(0, root.destroy)

        with patch.object(framing_preview.capture, "REPO", self.folder), \
             patch.object(framing_preview.tk, "Tk", return_value=self.root), \
             patch.object(framing_preview, "FramingPreview", side_effect=close_on_loop), \
             patch.object(self.root, "deiconify"):
            self.assertEqual(framing_preview.main([]), 0)
        self.assertFalse(lock.exists())
        self.assertEqual(list((self.folder / "captures").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
