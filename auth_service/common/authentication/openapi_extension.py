"""
OpenAPI Extension for CustomJWTAuthentication
Registers custom JWT authentication with drf-spectacular for Swagger/OpenAPI documentation
"""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from .jwt import CustomJWTAuthentication

'''
What Happens Without OpenApiAuthenticationExtension

Traveler opens Swagger UI
Swagger has no idea how auth works
It sends requests without passport
Security guard rejects them (401)
User says: “Auth is broken”
Auth is not broken. Docs are.

What Happens With OpenApiAuthenticationExtension
You hand the information desk a manual
Manual says:
“This airport uses Bearer JWT passports Put it in Authorization header”
Swagger UI shows 🔐 Authorize
User pastes token once
Swagger automatically attaches passport to every request
Security guard is happy
'''
class CustomJWTAuthenticationOpenApiExtension(OpenApiAuthenticationExtension):
    """
    Extension to register CustomJWTAuthentication with drf-spectacular.
    Allows Swagger UI to properly document JWT Bearer token authentication.
    
    This extension tells drf-spectacular how to represent CustomJWTAuthentication
    in the OpenAPI schema, enabling the "Authorize" button in Swagger UI.
    """
    
    target_class = CustomJWTAuthentication
    name = 'bearerAuth'  # OpenAPI security scheme name
    
    def get_security_definition(self, auto_schema):
        """
        Define how JWT Bearer authentication appears in the OpenAPI schema.
        
        Returns an OpenAPI security scheme object that describes:
        - Type: http (for Bearer tokens)
        - Scheme: bearer (for JWT Bearer authentication)
        - Bearer format: JWT (specifies JWT token format)
        - Description: User-friendly description
        """
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
            'description': 'JWT Bearer token authentication. Use format: Authorization: Bearer <jwt_token>'
        }
