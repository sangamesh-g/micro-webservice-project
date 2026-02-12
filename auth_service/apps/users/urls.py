from django.urls import path
from .views.auth import LoginView, RegisterView, RefreshTokenView, LogoutView
from .views.profile import (
    UserProfileView,
)
from .views.session import (
    UserSessionsView,
    SessionDetailView,
    SessionRevokeView,
    SessionRevokeAllView,
)
from .views.service import (
    HealthCheckView,
    ServiceInfoView,
)

urlpatterns = [
    # Authentication endpoints
    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegisterView.as_view(), name='register'),
    path('refresh/', RefreshTokenView.as_view(), name='refresh_token'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # Profile endpoints
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    
    # Session management endpoints
    path('sessions/', UserSessionsView.as_view(), name='user_sessions'),
    path('sessions/<uuid:session_id>/', SessionDetailView.as_view(), name='session_detail'),
    path('sessions/<uuid:session_id>/revoke/', SessionRevokeView.as_view(), name='session_revoke'),
    path('sessions/revoke-all/', SessionRevokeAllView.as_view(), name='sessions_revoke_all'),
    
    # Service endpoints
    path('health/', HealthCheckView.as_view(), name='health'),
    path('info/', ServiceInfoView.as_view(), name='info'),
]