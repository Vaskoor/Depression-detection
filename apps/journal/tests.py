from datetime import date, timedelta

from django.test import SimpleTestCase

from apps.journal.models import score_text, streak_days


class ScoringTest(SimpleTestCase):
    def test_lexicon_scores(self):
        self.assertLess(score_text("I feel hopeless and empty today"), 0)
        self.assertGreater(score_text("grateful and hopeful"), 0)
        self.assertEqual(score_text("plain text"), 0)

    def test_score_clamps(self):
        self.assertGreaterEqual(score_text("worthless worthless worthless " * 40), -10)


class StreakTest(SimpleTestCase):
    class FakeEntry:
        def __init__(self, d):
            self.entry_date = d

    def test_consecutive_days(self):
        today = date(2026, 3, 11)
        entries = [self.FakeEntry(today - timedelta(days=i)) for i in range(4)]
        self.assertEqual(streak_days(entries), 4)

    def test_gap_breaks_streak(self):
        today = date(2026, 3, 11)
        entries = [self.FakeEntry(today), self.FakeEntry(today - timedelta(days=3))]
        self.assertEqual(streak_days(entries), 1)
