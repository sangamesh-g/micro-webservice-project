"""
Django app configuration for Services
"""

from django.apps import AppConfig


class ServicesConfig(AppConfig):
    """
    AppConfig for inter-service communication
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'services'
    verbose_name = 'Service Communication'
