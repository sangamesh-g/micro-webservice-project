"""
API URLs for sample_service
"""

from django.urls import path
from .views import (
    PublicWelcomeView,
    CurrentUserContextView,
    UserTaskPreviewView,
)

urlpatterns = [
    path('public/welcome/', PublicWelcomeView.as_view(), name='public_welcome'),
    path('users/me/', CurrentUserContextView.as_view(), name='current_user_context'),
    path('users/task-preview/', UserTaskPreviewView.as_view(), name='user_task_preview'),
]
