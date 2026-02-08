"""
URL configuration for services app
"""

from django.urls import path
from .views import (
    UserProfileProxyView,
    UserSessionsProxyView,
    ServiceHealthView
)

app_name = 'services'

urlpatterns = [
    path('user/profile/', UserProfileProxyView.as_view(), name='user-profile-proxy'),
    path('user/sessions/', UserSessionsProxyView.as_view(), name='user-sessions-proxy'),
    path('health/', ServiceHealthView.as_view(), name='health-check'),
]
