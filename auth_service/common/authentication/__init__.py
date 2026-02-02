# Authentication module initialization
# Import extensions to register them with drf-spectacular
from .openapi_extension import CustomJWTAuthenticationOpenApiExtension
from .jwt import CustomJWTAuthentication

__all__ = [
    'CustomJWTAuthentication',
    'CustomJWTAuthenticationOpenApiExtension',
]
