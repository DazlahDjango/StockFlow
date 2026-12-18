
"""
Django application registration.
"""

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "django_filters",
    "drf_spectacular",
    "corsheaders",
    "django_celery_results",
    "django_celery_beat",
    'django_extensions',
]

PROJECT_APPS = [
    "apps.accounts",
    "apps.catalog",
    "apps.inventory",
    "apps.warehouse",
    "apps.suppliers",
    "apps.procurement",
    "apps.sales",
    "apps.reporting",
    "apps.common",
    "apps.tenants",
    "apps.configs"
]

INSTALLED_APPS = (
    DJANGO_APPS
    + THIRD_PARTY_APPS
    + PROJECT_APPS
)
