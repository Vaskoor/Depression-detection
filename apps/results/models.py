from django.db import models
from django.conf import settings


class FinalResult(models.Model):
    """Combined diagnosis from quiz (Naive Bayes) + video (CNN)."""

    SEVERITY_CHOICES = [
        ('minimal',  'Minimal'),
        ('mild',     'Mild'),
        ('moderate', 'Moderate'),
        ('severe',   'Severe'),
    ]

    DIAGNOSIS_CHOICES = [
        ('anxiety',          'Anxiety Disorder'),
        ('anxiety_mixed',    'Anxiety with Depressive Features'),
        ('ptsd',             'PTSD'),
        ('ptsd_blunted',     'PTSD with Emotional Blunting'),
        ('bipolar_manic',    'Bipolar — Manic Phase Indicators'),
        ('bipolar_depressive', 'Bipolar — Depressive Phase Indicators'),
        ('mild_depression',  'Possible Mild Depression'),
        ('none',             'No Significant Depression Detected'),
    ]

    user              = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz_response     = models.OneToOneField('quiz.QuizResponse',   on_delete=models.SET_NULL, null=True)
    video_analysis    = models.OneToOneField('video_analysis.VideoAnalysis', on_delete=models.SET_NULL, null=True, blank=True)
    combined_diagnosis = models.CharField(max_length=30, choices=DIAGNOSIS_CHOICES)
    severity          = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    severity_score    = models.FloatField()          # 0.0 – 1.0
    recommendations   = models.JSONField(default=list)
    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'final_results'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} | {self.combined_diagnosis} | {self.severity}"
