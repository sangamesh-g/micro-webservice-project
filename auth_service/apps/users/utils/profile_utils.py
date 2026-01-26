"""
Utility functions for user profile management across different projects.
"""

from django.contrib.auth import get_user_model
from apps.users.models.profile import UserProfile, UserPreference, UserActivity
from django.utils import timezone
import json

User = get_user_model()


class ProfileManager:
    """
    Utility class for managing user profiles across different projects.
    """
    
    @staticmethod
    def ensure_profile_exists(user):
        """
        Ensure user has a profile, create if doesn't exist.
        """
        profile, created = UserProfile.objects.get_or_create(user=user)
        return profile, created
    
    @staticmethod
    def get_profile_completion_percentage(user):
        """
        Calculate profile completion percentage based on filled fields.
        """
        try:
            profile = user.profile
            important_fields = [
                'bio', 'date_of_birth', 'phone_number', 'city', 'country',
                'job_title', 'company', 'avatar', 'timezone', 'language'
            ]
            
            completed_fields = sum(1 for field in important_fields if getattr(profile, field, None))
            return round((completed_fields / len(important_fields)) * 100, 2)
        except UserProfile.DoesNotExist:
            return 0
    
    