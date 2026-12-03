import re

from django.http import JsonResponse
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

from apps.accounts.access.platform import is_platform_superadmin
from apps.accounts.authentication import TenantAwareJWTAuthentication
from apps.tenants.access.resolver import resolve_membership, resolve_tenant
from apps.tenants.constants import TENANT_EXEMPT_PATH_PREFIXES


_TENANT_PATH_RE = re.compile(r"^/api/(?:v\d+/)?t/(?P<slug>[a-z0-9][a-z0-9-]{0,62})/")

_MFA_PATH_SUFFIXES = (
    "/auth/mfa/verify/",
    "/auth/mfa/enroll/",
    "/auth/mfa/confirm/",
    "/auth/mfa/disable/",
    "/auth/refresh/",
    "/auth/logout/",
    "/auth/password/reset/",
    "/auth/password/reset/confirm/",
)


class TenantContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = None
        request.tenant_membership = None
        request.tenant_slug = None
        request.platform_admin = False
        if self._is_exempt(request.path_info):
            self._authenticate(request)
            return self.get_response(request)
        match = _TENANT_PATH_RE.match(request.path_info)
        if match is None:
            self._authenticate(request)
            return self.get_response(request)
        slug = match.group("slug")
        request.tenant_slug = slug
        tenant = resolve_tenant(slug)
        if tenant is None:
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        request.tenant = tenant
        self._authenticate(request)
        if getattr(request, "auth_method", "") == "mfa_pending":
            if request.path_info.endswith(_MFA_PATH_SUFFIXES):
                return self.get_response(request)
            return self._denied("mfa_required", "Multi-factor authentication is required.", status=401)
        user = getattr(request, "user", None)
        if user is None or not getattr(user, "is_authenticated", False):
            return self._denied("authentication_required", "Authentication is required for tenant-scoped endpoints.", status=401)
        if is_platform_superadmin(user):
            request.tenant_membership = None
            request.platform_admin = True
            return self.get_response(request)
        membership = getattr(request, "tenant_membership", None) or resolve_membership(user, tenant)
        if membership is None:
            return self._denied("tenant_membership_required", "You are not a member of this tenant.")
        if not tenant.is_active and not request.path_info.rstrip("/").endswith("/activate"):
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        request.tenant_membership = membership
        return self.get_response(request)

    def _is_exempt(self, path):
        return any(path.startswith(prefix) for prefix in TENANT_EXEMPT_PATH_PREFIXES)

    def _authenticate(self, request):
        header = request.META.get("HTTP_AUTHORIZATION", "")
        if not header.startswith("Bearer "):
            return
        try:
            TenantAwareJWTAuthentication().authenticate(request)
        except (AuthenticationFailed, InvalidToken, TokenError):
            request.auth_error = "invalid_token"

    def _denied(self, code, message, status=403):
        return JsonResponse({"error": {"code": code, "message": message, "status": status}}, status=status)
