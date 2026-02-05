from django.db import models
from django.contrib.auth import get_user_model
from uuid import uuid4

User = get_user_model()


class UserSession(models.Model):
    """
    Tracks user sessions
    
    Each login creates a new session that tracks:
    - IP address
    - Session validity
    """
    
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sessions'
    )
    
    # Network
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
        help_text="IP address used during login"
    )
    
    # Session Metadata
    refresh_token_jti = models.CharField(
        max_length=255,
        unique=True,
        help_text="JWT ID (jti) of the refresh token for this session"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether the session is currently active"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(
        help_text="Session expiration time (based on refresh token lifetime)"
    )
    
    class Meta:
        db_table = 'user_sessions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['refresh_token_jti']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.ip_address or 'Unknown IP'} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
    
    def deactivate(self):
        """Deactivate this session"""
        self.is_active = False
        self.save(update_fields=['is_active', 'last_activity'])
    
    def is_expired(self):
        """Check if session has expired"""
        from django.utils import timezone
        return timezone.now() > self.expires_at