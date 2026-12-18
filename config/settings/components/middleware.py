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
    "apps.accounts.middleware.AccountAuthenticationMiddleware",
    "apps.tenants.middleware.TenantAccessMiddleware",
    "apps.common.middleware.RequestContextMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.accounts.middleware.MFAGateMiddleware",
    "apps.accounts.middleware.SessionActivityMiddleware",
    "apps.warehouse.middleware.WarehouseContextMiddleware",
    "apps.accounts.middleware.LoginAttemptMiddleware",
    "apps.tenants.middleware.TenantCleanupMiddleware",
    "apps.inventory.middleware.WarehouseScopeMiddleware",
    "apps.procurement.middleware.procurement_context.ProcurementContextMiddleware",
    "apps.sales.middleware.SalesContextMiddleware",
    "apps.reporting.middleware.report_scope.ReportScopeMiddleware",
    "apps.reporting.middleware.report_timing.ReportTimingMiddleware",
    "apps.configs.middleware.maintenance_mode.MaintenanceModeMiddleware",
]