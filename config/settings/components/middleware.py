
"""
Django middleware configuration.
"""

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    "corsheaders.middleware.CorsMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    # Custom middleware
    "apps.tenants.middleware.TenantContextMiddleware",
    "apps.warehouse.middleware.WarehouseContextMiddleware",
    "apps.tenants.middleware.TenantCleanupMiddleware",
    "apps.common.middleware.RequestContextMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
