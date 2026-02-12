"""
Service-to-Service Authentication Middleware

This middleware validates service-to-service requests by checking the service token
sent in the request headers. This is separate from user JWT authentication.

How it works:
1. Check if request has X-Service-Token and X-Service-Name headers
2. Validate the token against ALLOWED_SERVICES in settings
3. If valid, mark request as authenticated service request
4. If invalid, reject the request with 403 Forbidden
5. If no service headers, pass through to normal authentication (JWT)
"""

from django.conf import settings
from django.http import JsonResponse


class ServiceAuthenticationMiddleware:
    """
    Middleware to authenticate service-to-service requests
    
    This middleware runs before view processing and validates service tokens.
    It does NOT interfere with regular JWT user authentication.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Get service headers
        service_token = request.META.get('HTTP_X_SERVICE_TOKEN')
        service_name = request.META.get('HTTP_X_SERVICE_NAME')
        
        # If service headers are present, validate them
        if service_token or service_name:
            # Both headers must be present
            if not (service_token and service_name):
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': 'Both X-Service-Token and X-Service-Name headers are required for service requests'
                }, status=403)
            
            # Validate service token
            allowed_services = getattr(settings, 'ALLOWED_SERVICES', {})
            expected_token = allowed_services.get(service_name)
            
            if not expected_token:
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': f'Service "{service_name}" is not authorized',
                    'debug': f'Allowed services: {list(allowed_services.keys())}'
                }, status=403)
            
            if service_token != expected_token:
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': 'Invalid service token',
                    'debug_hint': 'Token mismatch - check SERVICE_TOKEN in calling service matches ALLOWED_SERVICES in this service'
                }, status=403)
            
            # Mark request as authenticated service request
            request.is_service_request = True
            request.service_name = service_name
        else:
            # No service headers, this is a regular request (user JWT auth will handle it)
            request.is_service_request = False
            request.service_name = None
        
        # Continue processing
        response = self.get_response(request)
        return response
