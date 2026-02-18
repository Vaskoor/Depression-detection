from django.urls import path
from .views import nearby_clinics_api

urlpatterns = [
    path('nearby/', nearby_clinics_api, name='api-clinics-nearby'),
]
