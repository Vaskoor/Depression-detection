from django.urls import path

from . import views

app_name = "journal"

urlpatterns = [
    path("dashboard/", views.journal_dashboard, name="dashboard"),
]
