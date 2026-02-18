from django.contrib import admin
from .models import VideoAnalysis

@admin.register(VideoAnalysis)
class VideoAnalysisAdmin(admin.ModelAdmin):
    list_display  = ('user', 'dominant_emotion', 'frames_processed', 'created_at')
    list_filter   = ('dominant_emotion',)
    search_fields = ('user__email',)
    ordering      = ('-created_at',)
