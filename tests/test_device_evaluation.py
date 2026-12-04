import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("evaluate_device", Path(__file__).resolve().parents[1] / "tools/model/evaluate_device.py")
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)
BOOT = [
    "I (1) MAIN: camera=ESP_OK inference=tflite_classification_pilot position=unknown",
    "I (2) tflite: Known-vector self-test PASS (1 int8 step tolerance), inference_ms=991",
    "I (3) SORTER: backend=tflite_classification_pilot model=1168582/1/raw-tflite/45ae5ffcdab4",
    "I (4) MAIN: state=unhomed armed=0 referenced=0 motors=simulated internal_free=127995 psram_free=3717292",
]


def state(cycle, name, fault="none"):
    return f"I (8) SORTER: cycle={cycle} state={name} fault={fault}"


def result(reason="low_confidence", bin_name="none"):
    return f"I (9) SORTER: backend={evaluation.BACKEND} reason={reason} bin={bin_name} capture_ms=308 inference_ms=1002"


def telemetry(sample="camera"):
    return (f"I (9) TFLITE_OBS: sample={sample} label=multiple_items confidence=0.410156 tied=0 "
            "invoke_ms=991 arena_used=98636 arena_reserved=196608 internal_free=128000 "
            "internal_largest=47000 internal_min=120000 psram_free=3700000 psram_min=3600000")


class DeviceEvaluationTest(unittest.TestCase):
    def booted(self):
        observer = evaluation.Observer()
        for line in BOOT:
            observer.feed(line)
        return observer

    def inference(self, observer, cycle=0):
        observer.begin()
        observer.feed(state(cycle, "inspect_capture"))
        observer.feed(state(cycle + 1, "inspect_inference"))

    def test_real_boot_and_ordered_observation(self):
        observer = self.booted()
        self.assertTrue(observer.ready)
        self.inference(observer)
        self.assertIsNone(observer.feed(result()))
        recorded = observer.feed(state(1, "unhomed"))
        self.assertEqual(recorded["inference_ms"], 1002)
        self.assertEqual(recorded["cycle"], 1)
        self.assertIsNone(recorded["confidence"])
        self.assertIsNone(recorded["predicted_label"])
        self.inference(observer, 1)
        observer.feed(result("accept", "recyclable"))
        self.assertEqual(observer.feed(state(2, "unhomed"))["bin"], "recyclable")

    def test_boot_refuses_mock_wrong_model_missing_selftest_and_hardware(self):
        for lines in (
            [BOOT[0].replace(evaluation.BACKEND, "mock")],
            [BOOT[2].replace("45ae5ffcdab4", "different")],
            [BOOT[0], BOOT[2], BOOT[3]],
            [*BOOT[:3], BOOT[3].replace("simulated", "hardware")],
            [*BOOT[:3], BOOT[3].replace("armed=0", "armed=1")],
            [BOOT[1].replace("PASS", "FAIL")],
        ):
            with self.subTest(lines=lines), self.assertRaises(evaluation.EvaluationError):
                observer = evaluation.Observer()
                for line in lines:
                    observer.feed(line)

    def test_no_stale_cancelled_faulted_or_duplicate_result(self):
        for lines in (
            [result()],
            [state(0, "inspect_capture"), state(2, "inspect_inference")],
            [state(0, "inspect_capture"), state(1, "unhomed")],
            [state(0, "inspect_capture"), state(1, "fault", "timeout")],
            [state(0, "inspect_capture"), state(1, "inspect_inference"), result(), result()],
            [state(0, "inspect_capture"), state(1, "inspect_inference"), result(), state(2, "unhomed")],
        ):
            with self.subTest(lines=lines), self.assertRaises(evaluation.EvaluationError):
                observer = self.booted()
                observer.begin()
                for line in lines:
                    observer.feed(line)

    def test_idle_activity_cycle_gap_and_reset_stop(self):
        for line in [state(0, "inspect_capture"), "rst:0x1", BOOT[0],
                     "Guru Meditation Error", "Brownout detector", "DOWNLOAD_BOOT"]:
            with self.subTest(line=line), self.assertRaises(evaluation.EvaluationError):
                self.booted().feed(line)
        observer = self.booted()
        self.inference(observer)
        observer.feed(result())
        observer.feed(state(1, "unhomed"))
        observer.begin()
        with self.assertRaises(evaluation.EvaluationError):
            observer.feed(state(3, "inspect_capture"))

    def test_failed_invalid_and_inconsistent_results_stop(self):
        for reason, bin_name in [("model_error", "none"), ("invalid_result", "none"),
                                 ("accept", "none"), ("low_confidence", "recyclable"),
                                 ("accept", "unlisted"), ("unlisted", "none")]:
            with self.subTest(reason=reason, bin=bin_name), self.assertRaises(evaluation.EvaluationError):
                observer = self.booted()
                self.inference(observer)
                observer.feed(result(reason, bin_name))

    def test_all_rejection_names_and_ansi(self):
        for reason in evaluation.REASONS - {"accept", "model_error", "invalid_result"}:
            observer = self.booted()
            self.inference(observer)
            observer.feed("\x1b[0;32m" + result(reason) + "\x1b[0m")
            self.assertEqual(observer.feed(state(1, "unhomed"))["decision"], reason)

    def test_credentials_are_discarded_and_partial_lines_buffered(self):
        for key in ["password", "token", "API key"]:
            self.assertEqual(evaluation.clean(f"WEB: {key}=test-fixture"), "")
        class Port:
            chunks = iter([b"first", b" part\n", b"next\n"])
            def read_until(self, *args):
                return next(self.chunks)
        reader = evaluation.Lines(Port())
        self.assertEqual(reader.read(), "")
        self.assertEqual(reader.read(), "first part\n")
        self.assertEqual(reader.read(), "next\n")

    def test_wait_is_bounded(self):
        class Reader:
            def read(self):
                return ""
        times = iter([0, 1, 2, 3])
        with self.assertRaisesRegex(evaluation.EvaluationError, "Timed out"):
            evaluation.wait_for(Reader(), self.booted(), lambda _: False, 2, lambda: next(times))

    def test_strict_boot_and_camera_telemetry_are_separate(self):
        observer=evaluation.Observer(require_telemetry=True)
        for line in [*BOOT[:3],telemetry("known_vector"),BOOT[3]]:
            observer.feed(line)
        self.assertEqual(observer.boot["known_vector"]["predicted_label"],"multiple_items")
        self.assertEqual(observer.boot["after_startup_memory"]["psram_free"],3717292)
        self.inference(observer)
        observer.feed(telemetry())
        observer.feed(result())
        recorded=observer.feed(state(1,"unhomed"))
        self.assertEqual(recorded["confidence"],0.410156)
        self.assertEqual(recorded["invoke_ms"],991)
        self.assertEqual(recorded["memory"]["arena_used"],98636)
        self.inference(observer,1)
        with self.assertRaisesRegex(evaluation.EvaluationError,"Missing prediction"):
            observer.feed(result())

    def test_strict_mode_refuses_old_firmware(self):
        observer=evaluation.Observer(require_telemetry=True)
        with self.assertRaisesRegex(evaluation.EvaluationError,"telemetry firmware"):
            for line in BOOT: observer.feed(line)

    def test_invalid_numeric_and_duplicate_telemetry_stop(self):
        for old,new in (("confidence=0.410156","confidence=nan"),
                        ("confidence=0.410156","confidence=1.1"),
                        ("invoke_ms=991","invoke_ms=-1"),
                        ("arena_used=98636","arena_used=999999"),
                        ("internal_min=120000","internal_min=999999"),
                        ("label=multiple_items","label=other"),
                        ("tied=0","tied=2"),
                        ("tied=0","tied=0 tied=1")):
            with self.subTest(new=new),self.assertRaises(evaluation.EvaluationError):
                evaluation.observation(telemetry().replace(old,new))
        observer=self.booted()
        with self.assertRaises(evaluation.EvaluationError): observer.feed(telemetry())
        self.inference(observer)
        observer.feed(telemetry())
        with self.assertRaises(evaluation.EvaluationError): observer.feed(telemetry())

    def test_tied_scores_are_reported_without_acceptance(self):
        observer=self.booted();self.inference(observer)
        observer.feed(telemetry().replace("tied=0","tied=1"))
        observer.feed(result("ambiguous_scores"))
        recorded=observer.feed(state(1,"unhomed"))
        self.assertTrue(recorded["score_tied"])
        self.assertEqual(recorded["bin"],"none")


if __name__ == "__main__":
    unittest.main()
