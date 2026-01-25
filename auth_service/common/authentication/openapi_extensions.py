"""
OpenAPI Extensions for Authentication

This module contains custom OpenAPI extensions for documenting authentication
in the API schema for Swagger UI.
"""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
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

class JWTAuthenticationExtension(OpenApiAuthenticationExtension):
    """
    Custom OpenAPI authentication extension for JWT tokens.
    
    This extension tells Swagger UI how to handle JWT authentication
    and provides the security scheme definition for the API documentation.
    """
    target_class = 'common.authentication.jwt.CustomJWTAuthentication'
    name = 'jwtAuth'
    priority = -1

    def get_security_definition(self, auto_schema):
        """
        Define the JWT security scheme for OpenAPI documentation.
        
        Returns:
            dict: Security scheme definition for JWT Bearer authentication
        """
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
            'description': (
                'JWT token authentication. '
                'Enter your JWT token in the format: `Bearer <your_token_here>`\n\n'
                'To get a token:\n'
                '1. Use the /auth/token/ endpoint to login\n'
                '2. Copy the access_token from the response\n'
                '3. Click "Authorize" and enter: Bearer <your_token>'
            )
        }