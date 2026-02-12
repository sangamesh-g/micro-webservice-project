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
    ]
