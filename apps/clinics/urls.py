from django.urls import path
from . import views

app_name = 'clinics'

urlpatterns = [
    path('', views.clinic_map, name='map'),
]
