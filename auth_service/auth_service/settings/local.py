from .base import *

DEBUG = True

SECRET_KEY = "local-dev-secret"

ALLOWED_HOSTS = []




'''
LOG RECORD
   ↓
LOGGER  → decides "should I log this?"
   ↓
HANDLER → decides "where does it go?"
   ↓
FORMATTER → decides "how does it look?"

logger levels: DEBUG < INFO < WARNING < ERROR < CRITICAL

if level set to DEBUG, it will log everything
if level set to INFO, it will log INFO, WARNING, ERROR, CRITICAL and skip DEBUG
if level set to WARNING, it will log WARNING, ERROR, CRITICAL and skip DEBUG and INFO
if level set to ERROR, it will log ERROR, CRITICAL and skip DEBUG, INFO and WARNING
if level set to CRITICAL, it will log CRITICAL and skip DEBUG, INFO, WARNING and ERROR

'''
# Logging Configuration
# LOGGING = {
#     'version': 1,
#     'disable_existing_loggers': False,
#     'formatters': {
#         'verbose': {
#             'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',# ERROR 2026-02-01 views 12345 14032 database failed
#             'style': '{',
#         },
#         'simple': {
#             'format': '{levelname} {asctime} {message}',# INFO 2026-02-01 User logged in
#             'style': '{',
#         },
#         'json': {
#             'format': '{{"level": "{levelname}", "time": "{asctime}", "module": "{module}", "message": "{message}"}}',# {"level": "ERROR", "time": "2026-02-01", "module": "views", "message": "database failed"}
#             'style': '{',
#         },
#     },
#     'handlers': {
#         'console': { # Handler to output logs to the console
#             'class': 'logging.StreamHandler',# “Send logs to terminal (stdout)”
#             'formatter': 'simple',
#             'level': 'INFO',
#         },
#         'file_general': {
#             'class': 'logging.handlers.RotatingFileHandler',
#             'filename': BASE_DIR / 'logs' / 'auth_service.log',
#             'maxBytes': 1024*1024*10,  # 10MB
#             'backupCount': 5,
#             'formatter': 'verbose',
#             'level': 'DEBUG',
#         },
#         'file_auth': {
#             'class': 'logging.handlers.RotatingFileHandler',
#             'filename': BASE_DIR / 'logs' / 'authentication.log',
#             'maxBytes': 1024*1024*5,  # 5MB
#             'backupCount': 3,
#             'formatter': 'json',
#             'level': 'INFO',
#         },
#         'file_security': {
#             'class': 'logging.handlers.RotatingFileHandler',
#             'filename': BASE_DIR / 'logs' / 'security.log',
#             'maxBytes': 1024*1024*5,  # 5MB
#             'backupCount': 5,
#             'formatter': 'json',
#             'level': 'WARNING',
#         },
#         'file_errors': {
#             'class': 'logging.handlers.RotatingFileHandler',
#             'filename': BASE_DIR / 'logs' / 'errors.log',
#             'maxBytes': 1024*1024*10,  # 10MB
#             'backupCount': 10,
#             'formatter': 'verbose',
#             'level': 'ERROR',
#         },
#     },
#     'loggers': {
#         # Django framework loggers
#         'django': {
#             'handlers': ['console', 'file_general'],
#             'level': 'INFO',
#             'propagate': False,
#         },
#         'django.request': {
#             'handlers': ['console', 'file_errors'],
#             'level': 'ERROR',
#             'propagate': False,
#         },
#         'django.security': {
#             'handlers': ['file_security'],
#             'level': 'WARNING',
#             'propagate': False,
#         },
#         # Application specific loggers
#         'apps.users': {
#             'handlers': ['console', 'file_general', 'file_auth'],
#             'level': 'DEBUG',
#             'propagate': False,
#         },
#         'apps.users.authentication': {
#             'handlers': ['console', 'file_auth', 'file_security'],
#             'level': 'INFO',
#             'propagate': False,
#         },
#         'apps.users.views': {
#             'handlers': ['console', 'file_general'],
#             'level': 'INFO',
#             'propagate': False,
#         },
#         'apps.users.services': {
#             'handlers': ['console', 'file_general', 'file_auth'],
#             'level': 'INFO',
#             'propagate': False,
#         },
#         'common.authentication': {
#             'handlers': ['console', 'file_auth', 'file_security'],
#             'level': 'INFO',
#             'propagate': False,
#         },
#         # Root logger
#         'root': {
#             'handlers': ['console', 'file_general'],
#             'level': 'INFO',
#         },
#     },
# }


