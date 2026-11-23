from django.utils.deprecation import MiddlewareMixin

from apps.accounts.constants import LoginAttemptResult
from apps.accounts.services.security.login_attempt import LoginAttemptService


class LoginAttemptMiddleware(MiddlewareMixin):
    LOGIN_PATH_SUFFIX = "/accounts/auth/login/"
    MFA_VERIFY_PATH_SUFFIX = "/accounts/auth/mfa/verify/"

    def process_response(self, request, response):
        path = getattr(request, "path", "") or ""
        if not (path.endswith(self.LOGIN_PATH_SUFFIX) or path.endswith(self.MFA_VERIFY_PATH_SUFFIX)):
            return response
        email = self._extract_email(request)
        if not email:
            return response
        tenant = getattr(request, "tenant", None)
        if response.status_code < 400:
            result = LoginAttemptResult.SUCCESS
            reason = ""
        elif response.status_code == 429:
            result = LoginAttemptResult.THROTTLED
            reason = "throttled"
        elif response.status_code == 401:
            result = LoginAttemptResult.INVALID_CREDENTIALS if path.endswith(self.LOGIN_PATH_SUFFIX) else LoginAttemptResult.INVALID_MFA
            reason = "unauthorized"
        else:
            result = LoginAttemptResult.INVALID_CREDENTIALS
            reason = f"http_{response.status_code}"
        if result == LoginAttemptResult.SUCCESS and hasattr(request, "auth_method") and request.auth_method == "mfa_pending":
            return response
        LoginAttemptService.record(email=email, result=result, tenant=tenant, user=getattr(request, "user", None) if getattr(request.user, "is_authenticated", False) else None, ip_address=getattr(request, "client_ip", ""), user_agent=getattr(request, "client_user_agent", ""), failure_reason=reason)
        return response

    def _extract_email(self, request):
        try:
            body = getattr(request, "data", None)
            if body and isinstance(body, dict):
                return (body.get("email") or "").strip().lower()
            import json
            raw = getattr(request, "body", b"") or b""
            if raw:
                payload = json.loads(raw.decode("utf-8"))
                if isinstance(payload, dict):
                    return (payload.get("email") or "").strip().lower()
        except Exception:
            return ""
        return ""