from django.db import models


class Clinic(models.Model):
    """Pre-seeded psychiatric clinic data."""
    name        = models.CharField(max_length=200)
    address     = models.TextField()
    city        = models.CharField(max_length=100)
    country     = models.CharField(max_length=100, default='US')
    phone       = models.CharField(max_length=30, blank=True)
    website     = models.URLField(blank=True)
    latitude    = models.FloatField()
    longitude   = models.FloatField()
    rating      = models.FloatField(null=True, blank=True)
    speciality  = models.CharField(max_length=200, default='Psychiatry / Mental Health')
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table  = 'clinics'
        ordering  = ['name']

    def __str__(self):
        return f"{self.name} — {self.city}"
