from django.contrib import admin
from .models import FinalResult

@admin.register(FinalResult)
class FinalResultAdmin(admin.ModelAdmin):
    list_display  = ('user', 'combined_diagnosis', 'severity', 'created_at')
    list_filter   = ('combined_diagnosis', 'severity')
    search_fields = ('user__email',)
    ordering      = ('-created_at',)
