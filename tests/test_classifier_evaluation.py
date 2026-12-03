"""Offline checks for candidate metrics; no downloaded weights or credentials."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('evaluate_classifier', Path(__file__).resolve().parents[1]/'tools/model/evaluate_classifier.py')
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)


class ClassifierEvaluationTest(unittest.TestCase):
    def test_confusion_orientation_and_missing_predictions(self):
        result = evaluation.summarize([[2,1],[0,0]], ['paper','cup'])
        self.assertEqual(result['accuracy'], 2/3)
        self.assertEqual(result['per_class'][0]['precision'], 1)
        self.assertEqual(result['per_class'][0]['recall'], 2/3)
        self.assertEqual(result['per_class'][1]['f1'], 0)

    def test_invalid_counts_and_labels_fail(self):
        for matrix, labels in (([[0,0],[0,0]],['a','b']), ([[1,-1],[0,1]],['a','b']),
                               ([[1,0],[0,1]],['a','a']), ([[1]],['a','b'])):
            with self.subTest(matrix=matrix,labels=labels), self.assertRaises(ValueError):
                evaluation.summarize(matrix,labels)

    def test_threshold_boundary_and_tie(self):
        self.assertEqual(evaluation.rank_scores([.6,.4],.6,1e-6),(0,False,True))
        self.assertEqual(evaluation.rank_scores([.59999,.40001],.6,1e-6),(0,False,False))
        self.assertEqual(evaluation.rank_scores([.5,.5],.5,1e-6),(0,True,False))

    def test_invalid_scores_fail(self):
        for values in ([],[1],[float('nan'),0],[float('inf'),0],[-.1,1.1],[.1,.1]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                evaluation.rank_scores(values,.6,1e-6)

    def artifact_fixture(self, root):
        names = ('model.tflite', 'model_float32.tflite', 'source_metrics.json',
                 'test_metrics.json', 'X_testing.npy', 'y_testing.npy')
        data = b'unit test artifact'
        for name in names:
            (root/name).write_bytes(data)
        manifest=dict(purpose='host-classification-evaluation-only',deployment_accepted=False,
                      source_project_id=676696,clone_project_id=1181541,impulse_id=1,
                      learning_block_id=9,input_shape=[1,96,96,1],
                      color='BT.601 grayscale normalized to 0..1',resize_mode='fit-shortest-axis',
                      license='BSD-3-Clause',
                      artifact_origin='Dashboard raw model downloads; no generated SDK source',
                      files={name:dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
                             for name in names})
        return manifest

    def test_reviewed_rgb_experiment_and_preprocessing(self):
        with tempfile.TemporaryDirectory() as directory:
            m=self.artifact_fixture(Path(directory))
            m.update(impulse_id=3,learning_block_id=16,training_job_id=57023730,
                     input_shape=[1,96,96,3],color='RGB normalized to 0..1')
            self.assertEqual(evaluation.model_contract(m),[1,96,96,3])
            for key,value,message in (('input_shape',[1,96,96,1],'preprocessing'),
                                      ('color','BGR','preprocessing'),
                                      ('resize_mode','stretch','preprocessing'),
                                      ('training_job_id',1,'experiment identity')):
                edited=copy.deepcopy(m);edited[key]=value
                with self.subTest(key=key), self.assertRaisesRegex(ValueError,message):
                    evaluation.model_contract(edited)

    def test_provenance_and_manifest_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            manifest=self.artifact_fixture(root)
            evaluation.verify_files(root,manifest)
            for key,value,message in (('deployment_accepted',True,'non-actuating'),
                                      ('source_project_id',1168582,'identity'),
                                      ('files',{'../model.tflite':{}},'Incomplete'),
                                      ('license','unknown','provenance')):
                edited=copy.deepcopy(manifest)
                edited[key]=value
                with self.subTest(key=key), self.assertRaisesRegex(ValueError,message):
                    evaluation.verify_files(root,edited)

    def test_corrupted_artifact_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            manifest=self.artifact_fixture(root)
            (root/'model.tflite').write_bytes(b'x'*manifest['files']['model.tflite']['bytes'])
            with self.assertRaisesRegex(ValueError,'Checksum mismatch: model.tflite'):
                evaluation.verify_files(root,manifest)
            (root/'model.tflite').write_bytes(b'x')
            with self.assertRaisesRegex(ValueError,'Size mismatch: model.tflite'):
                evaluation.verify_files(root,manifest)


if __name__ == '__main__':
    unittest.main()
