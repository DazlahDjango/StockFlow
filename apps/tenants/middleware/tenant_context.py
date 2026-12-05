import re

from django.http import JsonResponse

from apps.tenants.access.resolver import resolve_tenant
from apps.tenants.constants import TENANT_EXEMPT_PATH_PREFIXES


_TENANT_PATH_RE = re.compile(r"^/api/(?:tenants/)?(?:v\d+/)?t/(?P<slug>[a-z0-9][a-z0-9-]{0,62})/")


class TenantContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = None
        request.tenant_membership = None
        request.tenant_slug = None
        request.platform_admin = False
        if self._is_exempt(request.path_info):
            return self.get_response(request)
        match = _TENANT_PATH_RE.match(request.path_info)
        if match is None:
            return self.get_response(request)
        slug = match.group("slug")
        request.tenant_slug = slug
        tenant = resolve_tenant(slug)
        if tenant is None or tenant.is_deleted:
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        request.tenant = tenant
        is_activation_path = request.path_info.rstrip("/").endswith("/activate")
        if not tenant.is_active and not is_activation_path:
            return self._denied("tenant_not_found", "The requested tenant is not available.")
        return self.get_response(request)

    def _is_exempt(self, path):
        return any(path.startswith(prefix) for prefix in TENANT_EXEMPT_PATH_PREFIXES)

    def _denied(self, code, message, status=403):
        return JsonResponse({"error": {"code": code, "message": message, "status": status}}, status=status)
