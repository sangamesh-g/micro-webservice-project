from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiExample

from apps.users.models.profile import UserProfile
from apps.users.serializers.profile import (
    UserProfileSerializer,
    UserProfileCreateUpdateSerializer
)
from common.authentication.jwt import CustomJWTAuthentication
from common.throttling import ProfileRateThrottle

User = get_user_model()


class UserProfileView(APIView):
    """
    Get, create, or update user profile.
    """
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ProfileRateThrottle]  # Apply custom throttling for profile-related requests
    serializer_class = UserProfileSerializer
    
    @extend_schema(
        operation_id='profile_get',
        summary='Get User Profile',
        description='Retrieve the current authenticated user profile',
        tags=['Profile'],
        responses={
            200: UserProfileSerializer,
            404: {'type': 'object', 'properties': {'detail': {'type': 'string'}}}
        }
    )
    def get(self, request):
        """Get current user's profile"""
        try:
            profile = request.user.profile
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data)
        except UserProfile.DoesNotExist:
            return Response(
                {"detail": "Profile not found. Create a profile first."},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @extend_schema(
        operation_id='profile_create',
        summary='Create User Profile',
        description='Create a new user profile (only if one does not exist)',
        tags=['Profile'],
        request=UserProfileCreateUpdateSerializer,
        responses={
            201: UserProfileSerializer,
            400: {'type': 'object', 'properties': {'detail': {'type': 'string'}}}
        }
    )
    def post(self, request):
        """Create user profile"""
        try:
            # Check if profile already exists
            if hasattr(request.user, 'profile'):
                return Response(
                    {"detail": "Profile already exists. Use PUT to update."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            serializer = UserProfileCreateUpdateSerializer(data=request.data)
            if serializer.is_valid():
                profile = serializer.save(user=request.user)
                response_serializer = UserProfileSerializer(profile)
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"detail": f"Error creating profile: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @extend_schema(
        operation_id='profile_update',
        summary='Update User Profile',
        description='Update the current user profile',
        tags=['Profile'],
        request=UserProfileCreateUpdateSerializer,
        responses={
            200: UserProfileSerializer,
            400: {'type': 'object', 'properties': {'detail': {'type': 'string'}}}
        }
    )
    def put(self, request):
        """Update user profile"""
        try:
            profile, created = UserProfile.objects.get_or_create(user=request.user)
            serializer = UserProfileCreateUpdateSerializer(profile, data=request.data, partial=True)
            
            if serializer.is_valid():
                profile = serializer.save()
                response_serializer = UserProfileSerializer(profile)
                return Response(response_serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"detail": f"Error updating profile: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
