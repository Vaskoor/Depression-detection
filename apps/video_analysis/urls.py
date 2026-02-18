from django.urls import path
from . import views

app_name = 'video'

urlpatterns = [
    path('',       views.record_intro, name='intro'),
    path('record/', views.record_page,  name='record'),
]
