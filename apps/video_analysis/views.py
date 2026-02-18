import os
import json
import logging
from pathlib import Path

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.conf import settings

from .models import VideoAnalysis
from . import cnn_engine

logger = logging.getLogger(__name__)


@login_required
def record_intro(request):
    """Video recording instructions page."""
    return render(request, 'video/intro.html')


@login_required
def record_page(request):
    """Webcam recording page."""
    return render(request, 'video/record.html')


@login_required
@require_http_methods(['POST'])
def upload_and_analyze(request):
    """
    Receive a recorded video blob, run CNN analysis, save to DB.
    Called via AJAX from the frontend recorder.
    """
    if 'video' not in request.FILES:
        return JsonResponse({'error': 'No video file received.'}, status=400)

    video_file = request.FILES['video']

    # Validate size (max 100 MB)
    if video_file.size > 100 * 1024 * 1024:
        return JsonResponse({'error': 'Video file too large (max 100 MB).'}, status=400)

    # Save to media/videos/
    filename  = f"user_{request.user.pk}_{video_file.name}"
    save_path = default_storage.save(f'videos/{filename}', video_file)
    full_path = Path(settings.MEDIA_ROOT) / save_path

    try:
        result = cnn_engine.analyze_video(str(full_path))
    except Exception as exc:
        logger.exception("CNN analysis failed")
        # Fall back to neutral if CNN model not yet trained
        result = {
            'dominant_emotion': 'Neutral',
            'emotion_counts':   {e: 0 for e in cnn_engine.EMOTIONS},
            'emotion_timeline': [],
            'frames_processed': 0,
        }

    video_obj = VideoAnalysis.objects.create(
        user             = request.user,
        video_path       = str(save_path),
        dominant_emotion = result['dominant_emotion'],
        emotion_timeline = result['emotion_timeline'],
        emotion_counts   = result['emotion_counts'],
        frames_processed = result['frames_processed'],
    )

    request.session['video_analysis_id'] = video_obj.pk

    return JsonResponse({
        'success':           True,
        'video_analysis_id': video_obj.pk,
        'dominant_emotion':  result['dominant_emotion'],
        'emotion_counts':    result['emotion_counts'],
        'frames_processed':  result['frames_processed'],
    })
