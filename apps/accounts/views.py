from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from .forms import RegistrationForm, LoginForm, ProfileUpdateForm
from apps.quiz.models import QuizResponse
from apps.results.models import FinalResult

User = get_user_model()


def landing(request):
    """Public landing / home page."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return render(request, 'home.html')


@require_http_methods(['GET', 'POST'])
def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.first_name}! Your account has been created.")
        return redirect('accounts:dashboard')

    return render(request, 'accounts/register.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.first_name}!")
        return redirect(request.GET.get('next', 'accounts:dashboard'))

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out safely.")
    return redirect('accounts:landing')


@login_required
def dashboard(request):
    """User dashboard showing assessment history."""
    past_results = FinalResult.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_assessments = past_results.count()

    context = {
        'past_results': past_results,
        'total_assessments': total_assessments,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
@require_http_methods(['GET', 'POST'])
def profile_view(request):
    form = ProfileUpdateForm(
        request.POST  or None,
        request.FILES or None,
        instance=request.user
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {'form': form})
