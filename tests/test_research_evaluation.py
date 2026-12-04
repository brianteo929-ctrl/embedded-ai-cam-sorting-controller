from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/model'))
from evaluate_research import thresholds_from_validation, rejection_summary


class ResearchEvaluationTests(unittest.TestCase):
    def test_validation_boundary_and_fail_closed_classes(self):
        rows = [dict(truth='unknown',prediction='hazardous',confidence=.5,tied=False),
                dict(truth='hazardous',prediction='hazardous',confidence=.75,tied=False)]
        limits = thresholds_from_validation(rows,1/256)
        self.assertEqual(limits,dict(hazardous=.5+1/256,organic=None,recyclable=None))
        self.assertEqual(rejection_summary(rows,limits)['accepted_wrong'],0)
        tests = [dict(truth='hazardous',prediction='hazardous',confidence=.5+1/256,tied=False),
                 dict(truth='unknown',prediction='hazardous',confidence=.5,tied=False),
                 dict(truth='unknown',prediction='hazardous',confidence=.9,tied=True),
                 dict(truth='organic',prediction='organic',confidence=1,tied=False),
                 dict(truth='unknown',prediction='unknown',confidence=1,tied=False)]
        self.assertEqual(rejection_summary(tests,limits)['accepted'],1)

    def test_wrong_high_confidence_disables_class(self):
        rows = [dict(truth='unknown',prediction='organic',confidence=.99,tied=False),
                dict(truth='organic',prediction='organic',confidence=.9,tied=False)]
        limits = thresholds_from_validation(rows,1/256)
        self.assertIsNone(limits['organic'])
        self.assertEqual(rejection_summary(rows,limits)['accepted'],0)


if __name__ == '__main__':
    unittest.main()
