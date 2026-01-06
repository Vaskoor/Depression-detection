from django.db import models
from django.utils import timezone

MOOD_WORDS = {
    "hopeless": -2, "empty": -2, "worthless": -3, "exhausted": -1,
    "anxious": -1, "sad": -2, "angry": -1, "numb": -2,
    "calm": 1, "steady": 1, "grateful": 2, "rested": 1, "hopeful": 2,
    "energetic": 2, "focused": 1, "connected": 2,
}


class JournalEntry(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="journal_entries")
    entry_date = models.DateField(default=timezone.now)
    body = models.TextField()
    sleep_hours = models.FloatField(null=True, blank=True)
    mood_score = models.IntegerField(default=0, help_text="Lexicon score, range -10..10")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-entry_date"]
        unique_together = ("user", "entry_date")

    def __str__(self):
        return "%s %s" % (self.entry_date, self.mood_score)

    def save(self, *args, **kwargs):
        self.mood_score = score_text(self.body)
        super().save(*args, **kwargs)


def score_text(text):
    words = (text or "").lower().split()
    return max(-10, min(10, sum(MOOD_WORDS.get(w, 0) for w in words)))


def streak_days(entries):
    dates = sorted({e.entry_date for e in entries}, reverse=True)
    if not dates:
        return 0
    streak = 1
    for prev, cur in zip(dates, dates[1:]):
        if (prev - cur).days == 1:
            streak += 1
        else:
            break
    return streak


def weekly_trend(entries):
    last = [e for e in entries if (timezone.now().date() - e.entry_date).days <= 7]
    if len(last) < 2:
        return "not enough data"
    delta = sum(e.mood_score for e in last[:3]) / 3 - sum(e.mood_score for e in last[-3:]) / 3
    if delta > 1:
        return "improving"
    if delta < -1:
        return "declining"
    return "stable"
