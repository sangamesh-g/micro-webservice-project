from rest_framework import permissions
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiExample
import logging

from apps.users.models.profile import UserProfile
from apps.users.serializers.profile import (
    UserProfileSerializer,
    UserProfileCreateUpdateSerializer
)
from common.authentication.jwt import CustomJWTAuthentication
from common.throttling import ProfileRateThrottle
# Import response utilities for consistent response formatting
from common.responses import ProfileResponse
# Import custom exceptions for error handling
from common.exceptions import (
    ProfileNotFound,
    ValidationFailedException,
    ProfileAlreadyExists
)
from common.utils.logging import get_client_ip

# Get logger
logger = logging.getLogger('apps.users.views')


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
        """
        GET USER PROFILE ENDPOINT
        
        WHERE: GET /api/profile/
        WHEN: Authenticated user requests their profile
        RESPONSE FLOW:
        1. Retrieve user's profile from database
        2. Serialize profile data
        3. Return ProfileResponse.profile_retrieval_success()
        
        ERROR SCENARIOS:
        - User not authenticated → DRF returns 401 automatically
        - Profile doesn't exist → ProfileNotFound exception
        
        USES: ProfileResponse.profile_retrieval_success(), ProfileNotFound
        """
        # Log service-to-service request if applicable
        is_service_request = getattr(request, 'is_service_request', False)
        service_name = getattr(request, 'service_name', None)
        
        if is_service_request:
            print(f"\n🔄 [AUTH_SERVICE] Profile request from service: {service_name}")
            print(f"   User ID: {request.user.id}")
            print(f"   User Email: {request.user.email}\n")
            logger.info(
                f"[S2S] Profile retrieved by service | service={service_name} | "
                f"user_id={request.user.id}"
            )
        
        try:
            profile = request.user.profile
            logger.info(f"Profile retrieved | user_id={request.user.id}")
        except UserProfile.DoesNotExist:
            # NOT FOUND: Profile doesn't exist yet
            logger.warning(f"Profile not found | user_id={request.user.id}")
            raise ProfileNotFound(
                detail="Profile not found. Create a profile first."
            )
        
        serializer = UserProfileSerializer(profile)
        # RETURN SUCCESS: Use ProfileResponse for consistent formatting
        return ProfileResponse.profile_retrieval_success(profile_data=serializer.data)
    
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
        """
        CREATE USER PROFILE ENDPOINT
        
        WHERE: POST /api/profile/
        WHEN: Authenticated user creates their profile for the first time
        RESPONSE FLOW:
        1. Check if profile already exists for user
        2. Validate profile data using UserProfileCreateUpdateSerializer
        3. Create new profile linked to user
        4. Return ProfileResponse.profile_creation_success()
        
        ERROR SCENARIOS:
        - User not authenticated → DRF returns 401 automatically
        - Profile already exists → ProfileAlreadyExists exception
        - Validation fails → ValidationFailedException exception
        
        USES: ProfileResponse.profile_creation_success(), ProfileAlreadyExists, ValidationFailedException
        """
        client_ip = get_client_ip(request)
        
        # Check if profile already exists
        if hasattr(request.user, 'profile'):
            logger.warning(
                f"Profile creation failed | reason=already_exists | user_id={request.user.id} | ip={client_ip}"
            )
            raise ProfileAlreadyExists(
                detail="Profile already exists. Use PUT to update."
            )
        
        serializer = UserProfileCreateUpdateSerializer(data=request.data)
        # VALIDATION: Check if profile data is valid
        if not serializer.is_valid():
            logger.warning(
                f"Profile creation failed | reason=validation_error | user_id={request.user.id} | "
                f"ip={client_ip} | errors={serializer.errors}"
            )
            raise ValidationFailedException(
                detail="Profile creation validation failed",
                errors=serializer.errors
            )
        
        profile = serializer.save(user=request.user)
        logger.info(
            f"Profile created | user_id={request.user.id} | profile_id={profile.id} | ip={client_ip}"
        )
        
        response_serializer = UserProfileSerializer(profile)
        # RETURN SUCCESS: Use ProfileResponse for consistent formatting
        return ProfileResponse.profile_creation_success(profile_data=response_serializer.data)
    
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
        """
        UPDATE USER PROFILE ENDPOINT
        
        WHERE: PUT /api/profile/
        WHEN: Authenticated user updates their existing profile (or creates if doesn't exist)
        RESPONSE FLOW:
        1. Get or create profile for user (get_or_create ensures it exists)
        2. Validate partial updates using UserProfileCreateUpdateSerializer
        3. Update profile with provided fields (partial=True allows partial updates)
        4. Return ProfileResponse.profile_update_success()
        
        PARTIAL UPDATES:
        - Can send any combination of fields to update
        - All fields are optional (partial=True)
        - Omitted fields remain unchanged
        
        ERROR SCENARIOS:
        - User not authenticated → DRF returns 401 automatically
        - Validation fails → ValidationFailedException exception
        
        USES: ProfileResponse.profile_update_success(), ValidationFailedException
        """
        client_ip = get_client_ip(request)
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        
        serializer = UserProfileCreateUpdateSerializer(profile, data=request.data, partial=True)
        
        # VALIDATION: Check if update data is valid
        if not serializer.is_valid():
            logger.warning(
                f"Profile update failed | reason=validation_error | user_id={request.user.id} | "
                f"ip={client_ip} | errors={serializer.errors}"
            )
            raise ValidationFailedException(
                detail="Profile update validation failed",
                errors=serializer.errors
            )
        
        # Track which fields were updated
        updated_fields = list(serializer.validated_data.keys())
        profile = serializer.save()
        
        logger.info(
            f"Profile updated | user_id={request.user.id} | profile_id={profile.id} | "
            f"fields={','.join(updated_fields)} | ip={client_ip}"
        )
        
        response_serializer = UserProfileSerializer(profile)
        # RETURN SUCCESS: Use ProfileResponse for consistent formatting
        return ProfileResponse.profile_update_success(profile_data=response_serializer.data)
