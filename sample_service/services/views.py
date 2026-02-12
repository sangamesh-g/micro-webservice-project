"""
Service Communication Views
Endpoints that delegate to other microservices
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from common.authentication.jwt import ServiceJWTAuthentication
from .clients import AuthServiceClient, ServiceCommunicationError

logger = logging.getLogger(__name__)
