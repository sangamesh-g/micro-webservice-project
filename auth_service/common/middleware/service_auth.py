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

import logging
from django.conf import settings
from django.http import JsonResponse

logger = logging.getLogger(__name__)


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
        
        print(f"\n{'='*80}")
        print(f"[AUTH_SERVICE] Incoming Request to {request.path}")
        print(f"Method: {request.method}")
        print(f"Has Service Token: {bool(service_token)}")
        print(f"Has Service Name: {bool(service_name)}")
        if service_name:
            print(f"Service Name: {service_name}")
        print(f"IP: {self.get_client_ip(request)}")
        print(f"{'='*80}\n")
        
        # If service headers are present, validate them
        if service_token or service_name:
            # Both headers must be present
            if not (service_token and service_name):
                logger.warning(
                    f"[S2S AUTH] Incomplete service auth | path={request.path} | "
                    f"has_token={bool(service_token)} | has_name={bool(service_name)} | "
                    f"ip={self.get_client_ip(request)}"
                )
                print(f"❌ [AUTH_SERVICE] Service auth FAILED - Incomplete headers\n")
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': 'Both X-Service-Token and X-Service-Name headers are required for service requests'
                }, status=403)
            
            # Validate service token
            allowed_services = getattr(settings, 'ALLOWED_SERVICES', {})
            expected_token = allowed_services.get(service_name)
            
            if not expected_token:
                logger.warning(
                    f"[S2S AUTH] Unauthorized service | service={service_name} | "
                    f"path={request.path} | ip={self.get_client_ip(request)} | "
                    f"allowed_services={list(allowed_services.keys())}"
                )
                print(f"❌ [AUTH_SERVICE] Service '{service_name}' NOT in allowed list\n")
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': f'Service "{service_name}" is not authorized',
                    'debug': f'Allowed services: {list(allowed_services.keys())}'
                }, status=403)
            
            if service_token != expected_token:
                logger.warning(
                    f"[S2S AUTH] Invalid service token | service={service_name} | "
                    f"path={request.path} | ip={self.get_client_ip(request)}"
                )
                print(f"❌ [AUTH_SERVICE] Service token INVALID for '{service_name}'\n")
                return JsonResponse({
                    'error': 'Service authentication failed',
                    'detail': 'Invalid service token',
                    'debug_hint': 'Token mismatch - check SERVICE_TOKEN in calling service matches ALLOWED_SERVICES in this service'
                }, status=403)
            
            # Mark request as authenticated service request
            request.is_service_request = True
            request.service_name = service_name
            
            logger.info(
                f"[S2S AUTH] ✅ Service authenticated | service={service_name} | "
                f"path={request.path} | ip={self.get_client_ip(request)}"
            )
            print(f"✅ [AUTH_SERVICE] Service '{service_name}' authenticated successfully\n")
        else:
            # No service headers, this is a regular request (user JWT auth will handle it)
            request.is_service_request = False
            request.service_name = None
        
        # Continue processing
        response = self.get_response(request)
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
