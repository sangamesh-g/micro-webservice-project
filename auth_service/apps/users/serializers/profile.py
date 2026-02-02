from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.users.models.profile import UserProfile
from drf_spectacular.utils import extend_schema_field
import json

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model with computed fields.
    """
    age = serializers.SerializerMethodField()
    full_address = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'bio', 'date_of_birth', 'gender', 'phone_number',
            'address_line1', 'address_line2', 'city', 'state', 'country', 'postal_code',
            'avatar', 'avatar_url', 'job_title', 'company', 'department',
            'website', 'linkedin_url', 'github_url', 'timezone', 'language',
            'email_notifications', 'sms_notifications', 'profile_visibility',
            'age', 'full_address', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'age', 'full_address', 'avatar_url']
    
    @extend_schema_field(serializers.CharField)
    def get_avatar_url(self, obj) -> str:
        """Get avatar URL for profile picture"""
        return obj.get_avatar_url()
    
    @extend_schema_field(serializers.IntegerField)
    def get_age(self, obj) -> int:
        """Calculate user age from date of birth"""
        return obj.age
    
    @extend_schema_field(serializers.CharField)
    def get_full_address(self, obj) -> str:
        """Get complete formatted address"""
        return obj.full_address
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        if value:
            # Basic phone number validation (you can make this more sophisticated)
            import re
            if not re.match(r'^\+?[\d\s\-\(\)]+$', value):
                raise serializers.ValidationError("Invalid phone number format")
        return value


class UserProfileCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating user profiles with validation.
    """
    class Meta:
        model = UserProfile
        fields = [
            'bio', 'date_of_birth', 'gender', 'phone_number',
            'address_line1', 'address_line2', 'city', 'state', 'country', 'postal_code',
            'avatar', 'job_title', 'company', 'department',
            'website', 'linkedin_url', 'github_url', 'timezone', 'language',
            'email_notifications', 'sms_notifications', 'profile_visibility'
        ]
    
    def validate_date_of_birth(self, value):
        """Validate date of birth"""
        if value:
            from datetime import date
            if value > date.today():
                raise serializers.ValidationError("Date of birth cannot be in the future")
            # Check if age is reasonable (e.g., not older than 120 years)
            age = date.today().year - value.year
            if age > 120:
                raise serializers.ValidationError("Invalid date of birth")
        return value



class UserBasicSerializer(serializers.ModelSerializer):
    """
    Basic user serializer for public information.
    """
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'full_name', 'created_at', 'profile']
        read_only_fields = ['id', 'created_at']


class UserDetailedSerializer(serializers.ModelSerializer):
    """
    Detailed user serializer including profile and role information.
    """
    profile = UserProfileSerializer(read_only=True)
    role_names = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    recent_activities = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'full_name', 'is_active', 'is_staff',
            'created_at', 'profile', 'role_names', 'permissions', 'recent_activities'
        ]
        read_only_fields = ['id', 'created_at', 'role_names', 'permissions', 'recent_activities']
    
    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_role_names(self, obj):
        """Get list of user role names"""
        return list(obj.roles.filter(is_active=True).values_list('name', flat=True))
    
    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_permissions(self, obj):
        """Get list of user permissions"""
        return obj.get_all_permissions()
    
    @extend_schema_field(serializers.ListField(child=serializers.DictField()))
    def get_recent_activities(self, obj):
        """Get list of recent user activities"""
        return []  # Implement based on your activity tracking model

class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating basic user information.
    """
    profile = UserProfileCreateUpdateSerializer(required=False)
    
    class Meta:
        model = User
        fields = ['username', 'full_name', 'profile']
    
    def update(self, instance, validated_data):
        """Update user and profile information"""
        profile_data = validated_data.pop('profile', None)
        
        # Update user fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update or create profile
        if profile_data:
            profile, created = UserProfile.objects.get_or_create(
                user=instance,
                defaults=profile_data
            )
            if not created:
                for attr, value in profile_data.items():
                    setattr(profile, attr, value)
                profile.save()
        
        return instance