from django.urls import path
from .views import upload_and_analyze

urlpatterns = [
    path('analyze/', upload_and_analyze, name='api-video-analyze'),
]
