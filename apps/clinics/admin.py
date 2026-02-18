from django.contrib import admin
from .models import Clinic

@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display  = ('name', 'city', 'country', 'rating', 'is_active')
    list_filter   = ('country', 'is_active')
    search_fields = ('name', 'city')
