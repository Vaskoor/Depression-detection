from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('',              views.landing,      name='landing'),
    path('register/',     views.register_view, name='register'),
    path('accounts/login/',    views.login_view,    name='login'),
    path('accounts/logout/',   views.logout_view,   name='logout'),
    path('dashboard/',    views.dashboard,    name='dashboard'),
    path('profile/',      views.profile_view,  name='profile'),
]
