from django.contrib import admin

from .models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "entry_date", "mood_score", "sleep_hours")
    list_filter = ("entry_date",)
    search_fields = ("user__email",)
