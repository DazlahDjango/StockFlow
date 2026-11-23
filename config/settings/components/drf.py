REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_SCHEMA_CLASS": "apps.common.api.schema.TenantAwareAutoSchema",
    "DEFAULT_PAGINATION_CLASS": "apps.common.api.pagination.DefaultPageNumberPagination",
    "DEFAULT_RENDERER_CLASSES": [
        "apps.common.api.renderers.EnvelopeJSONRenderer",
    ],
    "PAGE_SIZE": 25,
    "EXCEPTION_HANDLER": "apps.common.api.exception_handler.stockflow_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/min",
        "auth": "60/min",
        "auth_login": "5/min",
        "auth_login_ip": "20/min",
        "auth_mfa_verify": "10/min",
        "auth_password_reset_request": "5/hour",
        "auth_password_reset_confirm": "10/hour",
        "auth_email_verification_resend": "3/hour",
        "auth_registration": "5/hour",
        "auth_invitation_accept": "10/hour",
        "auth_password_change": "5/hour",
        "auth_mfa_management": "10/hour",
        "auth_api_key_management": "20/hour",
        "auth_session_management": "30/hour",
        "auth_profile_update": "30/hour",
        "auth_avatar_upload": "10/hour",
        "invitation_accept": "10/min",
        "invitation_decline": "10/min",
    },
    "DATETIME_FORMAT": "%Y-%m-%dT%H:%M:%S%z",
    "COERCE_DECIMAL_TO_STRING": False,
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "StockFlow API",
    "DESCRIPTION": "Inventory and business operations management API.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SCHEMA_PATH_PREFIX": r"/api/v1",
    "SCHEMA_PATH_PREFIX_TRIM": True,
    "SORT_OPERATIONS": True,
    "SWAGGER_UI_SETTINGS": {
        "deepLinking": True,
        "persistAuthorization": True,
        "displayOperationId": False,
    },
}