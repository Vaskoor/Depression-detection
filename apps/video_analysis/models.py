from django.db import models
from django.conf import settings


class VideoAnalysis(models.Model):
    """Stores results from the 1-minute facial emotion analysis."""

    EMOTION_CHOICES = [
        ('Angry',    'Angry'),
        ('Disgust',  'Disgust'),
        ('Fear',     'Fear'),
        ('Happy',    'Happy'),
        ('Sad',      'Sad'),
        ('Surprise', 'Surprise'),
        ('Neutral',  'Neutral'),
    ]

    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video_path       = models.CharField(max_length=500, blank=True)
    dominant_emotion = models.CharField(max_length=20, choices=EMOTION_CHOICES)
    emotion_timeline = models.JSONField(default=list)   # [{frame, second, emotion}, …]
    emotion_counts   = models.JSONField(default=dict)   # {emotion: count}
    frames_processed = models.IntegerField(default=0)
    duration_seconds = models.IntegerField(default=60)
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'video_analysis'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} | {self.dominant_emotion} | {self.created_at:%Y-%m-%d}"

    @property
    def emotion_percentages(self):
        """Return emotion counts as percentages."""
        total = sum(self.emotion_counts.values()) or 1
        return {
            emotion: round(count / total * 100, 1)
            for emotion, count in self.emotion_counts.items()
        }
