import io
from pathlib import Path
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/data'))
import research_subset as subset


class ResearchSubsetTests(unittest.TestCase):
    def test_reject_public_output(self):
        with self.assertRaises(ValueError):
            subset.private_root(subset.REPO / 'docs/images')

    def test_extract_checks_crc_and_identity(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('source/test.jpg', b'bounded payload')
        with zipfile.ZipFile(stream) as archive:
            info = archive.infolist()[0]
        entry = {'name': info.filename, 'size': info.file_size,
                 'compressed_size': info.compress_size, 'method': info.compress_type,
                 'crc': info.CRC}
        self.assertEqual(subset.extract_entry(entry, stream.getvalue()), b'bounded payload')
        with self.assertRaises(ValueError):
            subset.extract_entry({**entry, 'crc': 0}, stream.getvalue())
        with self.assertRaises(ValueError):
            subset.extract_entry({**entry, 'name': 'different.jpg'}, stream.getvalue())

    def test_split_keeps_related_images_together(self):
        rows = [{'id': i, 'label': label, 'split_group': f'{label}-{i//3}'}
                for label in ['organic','recyclable','hazardous','unknown'] for i in range(90)]
        counts = subset.assign_splits(rows)
        for group in {x['split_group'] for x in rows}:
            self.assertEqual(len({x['split'] for x in rows if x['split_group']==group}),1)
        for split in ['training','validation','test']:
            self.assertTrue(all(counts[split][label]>=10 for label in counts[split]))
        previous = [x['split'] for x in rows]
        subset.assign_splits(rows)
        self.assertEqual(previous,[x['split'] for x in rows])

    def test_locked_split_rejects_leakage_and_camera_holdout(self):
        rows = [{'label': 'unknown', 'sha256': 'a', 'split_group': 'camera',
                 'split': 'training', 'training_only': True}]
        self.assertEqual(subset.validate_lock(rows)['training'], {'unknown': 1})
        with self.assertRaises(ValueError):
            subset.validate_lock([{**rows[0], 'split': 'test'}])
        with self.assertRaises(ValueError):
            subset.validate_lock(rows + [{**rows[0], 'sha256': 'b', 'split': 'test', 'training_only': False}])
        with self.assertRaises(ValueError):
            subset.validate_lock(rows + rows)


if __name__ == '__main__':
    unittest.main()
