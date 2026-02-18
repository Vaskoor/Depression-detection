from django.db import models
from django.conf import settings


class QuizResponse(models.Model):
    """Stores a user's quiz submission and the Naive Bayes prediction."""

    PREDICTION_CHOICES = [
        ('anxiety', 'Anxiety Disorder'),
        ('ptsd',    'PTSD'),
        ('bipolar', 'Bipolar Disorder'),
        ('none',    'No Significant Depression'),
    ]

    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    answers          = models.JSONField()           # list of 20 int values
    nb_prediction    = models.CharField(max_length=20, choices=PREDICTION_CHOICES)
    confidence_score = models.FloatField()          # 0.0 – 1.0
    probabilities    = models.JSONField(default=dict)  # per-class probs
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'quiz_responses'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} | {self.nb_prediction} ({self.confidence_score:.0%}) | {self.created_at:%Y-%m-%d}"

    def get_prediction_display_label(self):
        return dict(self.PREDICTION_CHOICES).get(self.nb_prediction, 'Unknown')
