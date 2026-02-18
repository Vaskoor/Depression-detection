from django.urls import path
from . import views

app_name = 'results'

urlpatterns = [
    path('',        views.result_page, name='result'),
    path('history/', views.history,    name='history'),
]
