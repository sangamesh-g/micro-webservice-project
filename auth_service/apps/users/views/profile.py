from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiExample

from apps.users.models.profile import UserProfile
from apps.users.serializers.profile import (
    UserProfileSerializer,
    UserProfileCreateUpdateSerializer
)
from common.authentication.jwt import CustomJWTAuthentication
from common.throttling import ProfileRateThrottle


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
            401: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Authentication required'}}},
            403: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Permission denied'}}},
            404: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Profile not found'}}}
        },
        examples=[
            OpenApiExample(
                'Get Profile Response',
                summary='Successful profile retrieval',
                value={
                    'id': 1,
                    'user_id': 1,
                    'bio': 'User biography',
                    'avatar': 'http://example.com/avatar.jpg',
                    'phone': '+1234567890',
                    'location': 'New York, NY',
                    'website': 'https://example.com',
                    'created_at': '2026-02-02T10:00:00Z',
                    'updated_at': '2026-02-02T10:00:00Z'
                },
                response_only=True,
            ),
            OpenApiExample(
                'Profile Not Found',
                summary='Profile does not exist',
                value={'detail': 'Profile not found. Create a profile first.'},
                response_only=True,
                status_codes=['404'],
            )
        ]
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
            400: {'type': 'object', 'properties': {'detail': {'type': 'string'}}},
            401: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Authentication required'}}},
            403: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Permission denied'}}},
            500: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Server error'}}}
        },
        examples=[
            OpenApiExample(
                'Create Profile Request',
                summary='Create new user profile',
                value={
                    'bio': 'User biography',
                    'avatar': 'http://example.com/avatar.jpg',
                    'phone': '+1234567890',
                    'location': 'New York, NY',
                    'website': 'https://example.com'
                },
                request_only=True,
            ),
            OpenApiExample(
                'Create Profile Response',
                summary='Successfully created profile',
                value={
                    'id': 1,
                    'user_id': 1,
                    'bio': 'User biography',
                    'avatar': 'http://example.com/avatar.jpg',
                    'phone': '+1234567890',
                    'location': 'New York, NY',
                    'website': 'https://example.com',
                    'created_at': '2026-02-02T10:00:00Z',
                    'updated_at': '2026-02-02T10:00:00Z'
                },
                response_only=True,
                status_codes=['201'],
            ),
            OpenApiExample(
                'Profile Already Exists',
                summary='Cannot create duplicate profile',
                value={'detail': 'Profile already exists. Use PUT to update.'},
                response_only=True,
                status_codes=['400'],
            )
        ]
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
        description='Update the current user profile (partially or completely)',
        tags=['Profile'],
        request=UserProfileCreateUpdateSerializer,
        responses={
            200: UserProfileSerializer,
            400: {'type': 'object', 'properties': {'detail': {'type': 'string'}}},
            401: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Authentication required'}}},
            403: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Permission denied'}}},
            500: {'type': 'object', 'properties': {'detail': {'type': 'string', 'description': 'Server error'}}}
        },
        examples=[
            OpenApiExample(
                'Update Profile Request',
                summary='Update user profile (partial)',
                description='You can send any combination of fields to update',
                value={
                    'bio': 'Updated biography',
                    'phone': '+9876543210'
                },
                request_only=True,
            ),
            OpenApiExample(
                'Update Profile Response',
                summary='Successfully updated profile',
                value={
                    'id': 1,
                    'user_id': 1,
                    'bio': 'Updated biography',
                    'avatar': 'http://example.com/avatar.jpg',
                    'phone': '+9876543210',
                    'location': 'New York, NY',
                    'website': 'https://example.com',
                    'created_at': '2026-02-02T10:00:00Z',
                    'updated_at': '2026-02-02T11:00:00Z'
                },
                response_only=True,
            )
        ]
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
