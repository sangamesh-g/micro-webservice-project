"""
API URLs for sample_service
"""

from django.urls import path
from .views import TestAuthView, PublicView

urlpatterns = [
    path('test-auth/', TestAuthView.as_view(), name='test-auth'),
    path('public/', PublicView.as_view(), name='public'),
]
