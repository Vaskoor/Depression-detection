"""
Depression Detection System - Root URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Landing page
    path('', include('apps.accounts.urls', namespace='accounts')),

    # Core modules
    path('quiz/',    include('apps.quiz.urls',            namespace='quiz')),
    path('video/',   include('apps.video_analysis.urls',  namespace='video')),
    path('clinics/', include('apps.clinics.urls',          namespace='clinics')),
    path('results/', include('apps.results.urls',          namespace='results')),

    # REST API endpoints
    path('api/quiz/',    include('apps.quiz.api_urls')),
    path('api/video/',   include('apps.video_analysis.api_urls')),
    path('api/clinics/', include('apps.clinics.api_urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
