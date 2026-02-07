# Authentication module initialization
# Import extensions to register them with drf-spectacular
from .openapi_extension import ServiceJWTAuthenticationOpenApiExtension
from .jwt import ServiceJWTAuthentication

__all__ = [
    'ServiceJWTAuthentication',
    'ServiceJWTAuthenticationOpenApiExtension',
]
