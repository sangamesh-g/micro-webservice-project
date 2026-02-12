"""
URL configuration for services app
"""

from django.urls import path
from .views import (
    AuthUserProfileProxyView,
    AuthUserSessionsProxyView,
    AuthServiceStatusProxyView,
    AuthUserLogoutProxyView,
)

app_name = 'services'

urlpatterns = [
    path('auth/profile/', AuthUserProfileProxyView.as_view(), name='auth_user_profile_proxy'),
    path('auth/sessions/', AuthUserSessionsProxyView.as_view(), name='auth_user_sessions_proxy'),
    path('auth/status/', AuthServiceStatusProxyView.as_view(), name='auth_service_status_proxy'),
    path('auth/logout/', AuthUserLogoutProxyView.as_view(), name='auth_user_logout_proxy'),
]
