from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    path('',       views.quiz_intro, name='intro'),
    path('start/', views.quiz_form,  name='form'),
]
