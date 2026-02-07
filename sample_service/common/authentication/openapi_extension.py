"""
OpenAPI Extension for ServiceJWTAuthentication
Registers JWT authentication with drf-spectacular for Swagger/OpenAPI documentation
"""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from .jwt import ServiceJWTAuthentication


class ServiceJWTAuthenticationOpenApiExtension(OpenApiAuthenticationExtension):
    """
    Extension to register ServiceJWTAuthentication with drf-spectacular.
    Allows Swagger UI to properly document JWT Bearer token authentication.
    
    This extension tells drf-spectacular how to represent ServiceJWTAuthentication
    in the OpenAPI schema, enabling the "Authorize" button in Swagger UI.
    
    Without this extension:
    - Swagger UI doesn't know how to handle authentication
    - No "Authorize" button appears
    - Users can't easily test protected endpoints
    - Documentation is incomplete
    
    With this extension:
    - Swagger UI shows a 🔐 "Authorize" button
    - Users can paste their JWT token once
    - Token is automatically attached to all requests
    - Protected endpoints can be tested easily
    """
    
    target_class = ServiceJWTAuthentication
    name = 'jwtAuth'  # Must match SPECTACULAR_SETTINGS securityScheme name
    
    def get_security_definition(self, auto_schema):
        """
        Define how JWT Bearer authentication appears in the OpenAPI schema.
        
        Returns an OpenAPI security scheme object that describes:
        - Type: http (for Bearer tokens)
        - Scheme: bearer (for JWT Bearer authentication)
        - Bearer format: JWT (specifies JWT token format)
        - Description: User-friendly instructions
        
        This method is called by drf-spectacular when generating the OpenAPI schema.
        The returned dictionary becomes part of the `components.securitySchemes`
        section in the OpenAPI specification.
        """
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
            'description': (
                'JWT Bearer token authentication from Auth Service. '
                'Get your token from http://localhost:8000/api/auth/login/ '
                'and paste it here (without "Bearer" prefix).'
            )
        }
