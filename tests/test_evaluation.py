from django.test import SimpleTestCase

from ml.evaluation import confusion_matrix, precision_recall_f1, roc_auc


class EvaluationTest(SimpleTestCase):
    def test_confusion_matrix(self):
        cm = confusion_matrix([1, 1, 0, 0, 1, 0], [1, 0, 0, 0, 1, 1])
        self.assertEqual(cm["tp"], 2)
        self.assertEqual(cm["fp"], 1)
        self.assertEqual(cm["fn"], 1)
        self.assertEqual(cm["tn"], 2)

    def test_metrics(self):
        cm = {"tp": 3, "fp": 1, "fn": 1, "tn": 5}
        m = precision_recall_f1(cm)
        self.assertEqual(m["precision"], 0.75)
        self.assertEqual(m["recall"], 0.75)

    def test_auc_perfect_and_useless(self):
        self.assertEqual(roc_auc([1, 1, 0, 0], [0.9, 0.8, 0.2, 0.1]), 1.0)
        self.assertEqual(roc_auc([1, 1, 0, 0], [0.5, 0.5, 0.5, 0.5]), 0.5)
