import json
import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .questions import QUESTIONS
from .models import QuizResponse
from . import ml_engine

logger = logging.getLogger(__name__)


@login_required
def quiz_intro(request):
    """Quiz landing / instructions page."""
    return render(request, 'quiz/intro.html')


@login_required
def quiz_form(request):
    """Render all 20 questions."""
    context = {
        'questions':     QUESTIONS,
        'total_questions': len(QUESTIONS),
    }
    return render(request, 'quiz/quiz.html', context)


@login_required
@require_http_methods(['POST'])
def submit_quiz(request):
    """Process quiz answers, run Naive Bayes, save result."""
    try:
        body = json.loads(request.body)
        answers = body.get('answers', [])

        if len(answers) != 20:
            return JsonResponse({'error': 'Please answer all 20 questions.'}, status=400)

        if not all(isinstance(a, int) and 0 <= a <= 4 for a in answers):
            return JsonResponse({'error': 'Invalid answer values.'}, status=400)

        # Run prediction
        result = ml_engine.predict(answers)

        # Persist to database
        quiz_response = QuizResponse.objects.create(
            user             = request.user,
            answers          = answers,
            nb_prediction    = result['label'],
            confidence_score = result['confidence'],
            probabilities    = result['probabilities'],
        )

        # Store session reference for result page
        request.session['quiz_response_id'] = quiz_response.pk

        # Safety check: if Q18 (index 17) answer >= 3, flag crisis
        crisis = answers[17] >= 3

        return JsonResponse({
            'success':         True,
            'quiz_response_id': quiz_response.pk,
            'prediction':      result['label'],
            'confidence':      result['confidence'],
            'probabilities':   result['probabilities'],
            'crisis':          crisis,
            'redirect_url':    f'/results/?quiz_id={quiz_response.pk}',
        })

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)
    except Exception as exc:
        logger.exception("Quiz submission failed")
        return JsonResponse({'error': 'An unexpected error occurred. Please try again.'}, status=500)
