from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

from apps.accounts.exceptions import MFARequiredError


class MFAGateMiddleware(MiddlewareMixin):
    MFA_VERIFY_PATH = "/accounts/auth/mfa/verify/"
    MFA_ENROLL_PATH = "/accounts/auth/mfa/enroll/"
    MFA_CONFIRM_PATH = "/accounts/auth/mfa/confirm/"
    MFA_DISABLE_PATH = "/accounts/auth/mfa/disable/"
    EXEMPT_SUFFIXES = (
        "/accounts/auth/mfa/verify/",
        "/accounts/auth/mfa/enroll/",
        "/accounts/auth/mfa/confirm/",
        "/accounts/auth/mfa/disable/",
        "/accounts/auth/refresh/",
        "/accounts/auth/logout/",
        "/accounts/auth/password/reset/",
        "/accounts/auth/password/reset/confirm/",
    )

    def process_request(self, request):
        if getattr(request, "auth_method", "") != "mfa_pending":
            return None
        path = getattr(request, "path", "") or ""
        if path.endswith(self.EXEMPT_SUFFIXES):
            return None
        error = MFARequiredError()
        return JsonResponse(error.to_dict(), status=error.status_code)