from django.urls import path
from .views import submit_quiz

urlpatterns = [
    path('submit/', submit_quiz, name='api-quiz-submit'),
]
