from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import JournalEntry, streak_days, weekly_trend


@login_required
def journal_dashboard(request):
    entries = JournalEntry.objects.filter(user=request.user)[:60]
    return render(request, "journal/dashboard.html", {
        "entries": entries,
        "streak": streak_days(list(entries)),
        "trend": weekly_trend(list(entries)),
    })
