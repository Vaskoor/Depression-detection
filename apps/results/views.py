import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from apps.quiz.models import QuizResponse
from apps.video_analysis.models import VideoAnalysis
from .models import FinalResult
from .diagnosis import fuse_results, CRISIS_RESOURCES

logger = logging.getLogger(__name__)


@login_required
def result_page(request):
    """
    Display the final diagnosis result.
    Accepts ?quiz_id= or reads from session.
    """
    quiz_id  = request.GET.get('quiz_id') or request.session.get('quiz_response_id')
    video_id = request.session.get('video_analysis_id')

    if not quiz_id:
        return redirect('quiz:intro')

    quiz_response  = get_object_or_404(QuizResponse, pk=quiz_id, user=request.user)
    video_analysis = None
    if video_id:
        try:
            video_analysis = VideoAnalysis.objects.get(pk=video_id, user=request.user)
        except VideoAnalysis.DoesNotExist:
            pass

    # Check if result already exists for this quiz response
    existing = FinalResult.objects.filter(quiz_response=quiz_response).first()
    if existing:
        final_result = existing
    else:
        # Compute and persist
        fusion = fuse_results(quiz_response, video_analysis)
        final_result = FinalResult.objects.create(
            user               = request.user,
            quiz_response      = quiz_response,
            video_analysis     = video_analysis,
            combined_diagnosis = fusion['combined_diagnosis'],
            severity           = fusion['severity'],
            severity_score     = fusion['severity_score'],
            recommendations    = fusion['recommendations'],
        )

    # Clear session flags
    request.session.pop('quiz_response_id', None)
    request.session.pop('video_analysis_id', None)

    # Prepare chart data for Chart.js
    prob_data = quiz_response.probabilities
    emotion_data = {}
    if video_analysis:
        emotion_data = video_analysis.emotion_counts

    context = {
        'result':          final_result,
        'quiz_response':   quiz_response,
        'video_analysis':  video_analysis,
        'prob_data':       prob_data,
        'emotion_data':    emotion_data,
        'crisis':          quiz_response.answers[17] >= 3,
        'crisis_resources': CRISIS_RESOURCES,
        'severity_percent': int(final_result.severity_score * 100),
    }
    return render(request, 'results/result.html', context)


@login_required
def history(request):
    """All past results for the logged-in user."""
    results = FinalResult.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'results/history.html', {'results': results})
