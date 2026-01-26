from rest_framework import serializers
from django.contrib.auth import get_user_model
from .profile import UserBasicSerializer, UserDetailedSerializer, UserUpdateSerializer

User = get_user_model()


class UserListSerializer(UserBasicSerializer):
    """
    Serializer for listing users with basic information.
    """
    pass


class UserDetailSerializer(UserDetailedSerializer):
    """
    Serializer for user detail view with full information.
    """
    pass


class UserUpdateSerializer(UserUpdateSerializer):
    """
    Serializer for updating user information.
    """
    pass