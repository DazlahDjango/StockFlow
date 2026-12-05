from django.http import JsonResponse

from apps.accounts.access.platform import is_platform_superadmin
from apps.tenants.access.resolver import resolve_membership


_TENANT_PREAUTH_PATH_SUFFIXES = (
    "/accounts/auth/login/",
    "/accounts/auth/mfa/verify/",
    "/accounts/auth/refresh/",
    "/accounts/invitations/accept/",
)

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


class TenantAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not getattr(request, "tenant_slug", None):
            return self.get_response(request)
        if request.path_info.endswith(_TENANT_PREAUTH_PATH_SUFFIXES):
            return self.get_response(request)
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

        membership = getattr(request, "tenant_membership", None) or resolve_membership(user, request.tenant)
        if membership is None:
            return self._denied("tenant_membership_required", "You are not a member of this tenant.")
        request.tenant_membership = membership
        return self.get_response(request)

    def _denied(self, code, message, status=403):
        return JsonResponse({"error": {"code": code, "message": message, "status": status}}, status=status)
