from django.contrib import admin
from .models import QuizResponse


@admin.register(QuizResponse)
class QuizResponseAdmin(admin.ModelAdmin):
    list_display  = ('user', 'nb_prediction', 'confidence_score', 'created_at')
    list_filter   = ('nb_prediction',)
    search_fields = ('user__email',)
    readonly_fields = ('answers', 'probabilities', 'created_at')
    ordering = ('-created_at',)
