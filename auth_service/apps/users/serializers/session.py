from rest_framework import serializers
from django.utils import timezone
from ..models.session import UserSession


class EmptySerializer(serializers.Serializer):
    """Use for endpoints that do not accept a request body."""
    pass


class SessionSerializer(serializers.ModelSerializer):
    """
    Serializer for displaying session information
    """
    is_current = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = UserSession
        fields = [
            'id',
            'ip_address',
            'is_active',
            'is_current',
            'is_expired',
            'created_at',
            'last_activity',
            'expires_at',
        ]
        read_only_fields = fields
    
    def get_is_current(self, obj: UserSession) -> bool:
        """Check if this is the current session"""
        request = self.context.get('request')
        if not request:
            return False
        
        # Check if the current request's refresh token matches this session
        current_jti = self.context.get('current_session_jti')
        return obj.refresh_token_jti == current_jti if current_jti else False
    
    def get_is_expired(self, obj: UserSession) -> bool:
        """Check if session is expired"""
        return obj.is_expired()


class SessionListSerializer(serializers.ModelSerializer):
    """
    Minimal serializer for listing sessions
    """
    is_current = serializers.SerializerMethodField()
    
    class Meta:
        model = UserSession
        fields = [
            'id',
            'ip_address',
            'is_active',
            'is_current',
            'created_at',
            'last_activity',
        ]
        read_only_fields = fields
    
    def get_is_current(self, obj: UserSession) -> bool:
        request = self.context.get('request')
        if not request:
            return False
        current_jti = self.context.get('current_session_jti')
        return obj.refresh_token_jti == current_jti if current_jti else False

