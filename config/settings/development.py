
"""
Development settings for StockFlow.
"""

from .base import *

DEBUG = env.bool("DEBUG", default=True)

ALLOWED_HOSTS = env.list(
    "ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1"],
)

# Local development email output
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Development-specific security settings
SECURE_SSL_REDIRECT = False

SESSION_COOKIE_SECURE = False

CSRF_COOKIE_SECURE = False
