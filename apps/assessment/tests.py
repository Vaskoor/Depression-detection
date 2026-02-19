from django.test import SimpleTestCase

from apps.assessment.phq9 import score_phq9, item9_guidance


class PHQ9Test(SimpleTestCase):
    def test_severity_bands(self):
        self.assertEqual(score_phq9([0] * 9)["severity"], "minimal")
        self.assertEqual(score_phq9([1] * 9)["severity"], "mild")
        self.assertEqual(score_phq9([2] * 9)["severity"], "moderately severe")
        self.assertEqual(score_phq9([3] * 9)["severity"], "severe")

    def test_self_harm_flag(self):
        r = score_phq9([0, 0, 0, 0, 0, 0, 0, 0, 1])
        self.assertTrue(r["self_harm_flag"])
        self.assertIn("crisis", item9_guidance())

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            score_phq9([0] * 8)
        with self.assertRaises(ValueError):
            score_phq9([4] * 9)
