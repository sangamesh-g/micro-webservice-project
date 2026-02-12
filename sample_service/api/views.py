"""
Test endpoint to verify JWT authentication works
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from common.authentication.jwt import ServiceJWTAuthentication

logger = logging.getLogger(__name__)

