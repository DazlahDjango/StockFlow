import re

from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

from apps.tenants.access.resolver import resolve_membership, resolve_tenant
from apps.tenants.constants import TENANT_EXEMPT_PATH_PREFIXES


_TENANT_PATH_RE = re.compile(r"^/api/(?:v\d+/)?t/(?P<slug>[a-z0-9][a-z0-9-]{0,62})/")


class TenantContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = None
        request.tenant_membership = None
        request.tenant_slug = None
        if self._is_exempt(request.path_info):
            return self.get_response(request)
        match = _TENANT_PATH_RE.match(request.path_info)
        if match is None:
            return self.get_response(request)
        slug = match.group("slug")
        request.tenant_slug = slug

        user = self._authenticate(request)
        if user is None:
            return self._denied("authentication_required", "Authentication is required for tenant-scoped endpoints.")

        tenant = resolve_tenant(slug)
        if tenant is None:
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        membership = resolve_membership(user, tenant)
        if membership is None:
            return self._denied("tenant_membership_required", "You are not a member of this tenant.")
        if not tenant.is_active and not request.path_info.rstrip("/").endswith("/activate"):
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        request.tenant = tenant
        request.tenant_membership = membership
        return self.get_response(request)

    def _is_exempt(self, path):
        return any(path.startswith(prefix) for prefix in TENANT_EXEMPT_PATH_PREFIXES)

    def _authenticate(self, request):
        # If Django already authenticated the user (e.g., session auth), use that.
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            return user
        # Otherwise, try JWT.
        try:
            jwt_auth = JWTAuthentication()
            result = jwt_auth.authenticate(request)
            if result is None:
                return None
            user, _ = result
            request.user = user
            return user
        except (InvalidToken, TokenError):
            return None

    def _denied(self, code, message):
        return JsonResponse({"error": {"code": code, "message": message, "status": 403}}, status=403)