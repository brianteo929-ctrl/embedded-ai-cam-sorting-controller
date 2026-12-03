"""Optional integration checks; requires the pinned downloaded model/test artifacts."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import smoke_tflite as smoke


class PretrainedSmokeTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((smoke.REPO / "config/pretrained_smoke_337762.json").read_text())
        self.artifacts = smoke.REPO / "build/model-artifacts/ei1181130-v3"

    def test_real_reference_vectors(self):
        result = smoke.run(self.artifacts, self.manifest)
        self.assertEqual(result["vectors_executed"], 38)
        self.assertEqual(result["source_annotation_objects"], {"battery": 17, "cotton bud": 21})

    def test_missing_model_fails(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileNotFoundError):
                smoke.run(Path(root), self.manifest)

    def test_checksum_mismatch_fails(self):
        self.manifest["files"]["model.tflite"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            smoke.run(self.artifacts, self.manifest)

    def test_metadata_mismatch_fails(self):
        for field, value in (("input_shape", [1, 48, 48, 3]), ("output_quantization", [1/128, -128])):
            with self.subTest(field=field):
                manifest = copy.deepcopy(self.manifest)
                manifest[field] = value
                with self.assertRaisesRegex(ValueError, "Wrong (input|output)"):
                    smoke.run(self.artifacts, manifest)

    def test_reference_output_regression_fails(self):
        self.manifest["reference_output_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Reference output regression"):
            smoke.run(self.artifacts, self.manifest)

    def test_application_manifest_is_rejected(self):
        self.manifest["purpose"] = "production"
        with self.assertRaisesRegex(ValueError, "Wrong manifest purpose"):
            smoke.run(self.artifacts, self.manifest)


if __name__ == "__main__":
    unittest.main()
