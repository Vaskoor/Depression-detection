from django.conf import settings


def global_settings(request):
    """Inject commonly used settings into every template context."""
    return {
        'GOOGLE_MAPS_API_KEY': settings.GOOGLE_MAPS_API_KEY,
        'SITE_NAME': 'MindScan',
        'SUPPORT_EMAIL': 'support@mindscan.app',
    }
