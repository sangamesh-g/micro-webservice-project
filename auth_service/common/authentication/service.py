import logging

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

logger = logging.getLogger("common.authentication")


class ServiceTokenAuthentication(BaseAuthentication):
    """
    Authenticate internal service-to-service requests using static service headers.
    """

    def authenticate(self, request):
        service_token = request.META.get("HTTP_X_SERVICE_TOKEN")
        service_name = request.META.get("HTTP_X_SERVICE_NAME")

        if not service_token and not service_name:
            return None

        if not (service_token and service_name):
            raise AuthenticationFailed(
                "Both X-Service-Token and X-Service-Name headers are required."
            )

        allowed_services = getattr(settings, "ALLOWED_SERVICES", {})
        expected_token = allowed_services.get(service_name)
        if not expected_token:
            raise AuthenticationFailed(f'Service "{service_name}" is not authorized.')

        if service_token != expected_token:
            raise AuthenticationFailed("Invalid service token.")

        principal = type(
            "ServicePrincipal",
            (),
            {
                "id": service_name,
                "username": service_name,
                "email": "",
                "is_staff": False,
                "is_active": True,
                "is_authenticated": True,
                "is_anonymous": False,
            },
        )()

        auth_context = {"auth_type": "service", "service_name": service_name}
        logger.info("Service auth success | service=%s | path=%s", service_name, request.path)
        return principal, auth_context
