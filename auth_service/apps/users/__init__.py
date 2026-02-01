# Import OpenAPI extension to ensure it's loaded
try:
    from common.authentication.openapi_extension import JWTAuthExtension
except ImportError:
    pass  # Extension file might not exist yet