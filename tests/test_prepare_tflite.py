import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("prepare_tflite", ROOT / "tools/model/prepare_tflite.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class TflitePreparationTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "config/tflite_pilot_1168582_v1.json").read_text())

    def test_pinned_manifest_and_rejections(self):
        tool.validate_manifest(self.manifest)
        cases = [("purpose", "production"), ("deployment_accepted", True), ("project_id", 1),
                 ("input_shape", [1,96,96,3]), ("output_shape", [1,12,12,3]),
                 ("labels", ["paper", "paper", "unknown", "background"]),
                 ("resize_mode", "squash"), ("input_quantization", [float('nan'), -128]),
                 ("output_quantization", [.003, 128]), ("arena_bytes", 524304),
                 ("model_bytes", 524289), ("model_license", ""),
                 ("artifact_origin", "C++ SDK extraction"), ("runtime_version", "latest")]
        for key, value in cases:
            with self.subTest(key=key):
                m = copy.deepcopy(self.manifest); m[key] = value
                with self.assertRaises(ValueError):
                    tool.validate_manifest(m)

    def test_corrupt_artifact_fails_before_runtime_import(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder); (path / "model.tflite").write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError, "checksum"):
                tool.verify_files(path, self.manifest)

    def test_install_path_rejects_source_tree_and_existing_directory(self):
        with self.assertRaisesRegex(ValueError, "ignored build"):
            tool.install(b'unused', self.manifest, ROOT / 'components/sorter_model')
        with tempfile.TemporaryDirectory(dir=ROOT / 'build') as folder:
            path = Path(folder) / 'sorter_model'; path.mkdir()
            with self.assertRaisesRegex(ValueError, "Output exists"):
                tool.install(b'unused', self.manifest, path)


if __name__ == '__main__':
    unittest.main()
