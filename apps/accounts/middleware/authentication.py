import hashlib

from django.utils.deprecation import MiddlewareMixin
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

from apps.accounts.access.platform import attach_access, build_platform_context, is_platform_superadmin
from apps.accounts.authentication import TenantAwareJWTAuthentication, bind_tenant_user
from apps.accounts.models.api_key import APIKey


class AccountAuthenticationMiddleware(MiddlewareMixin):
    AUTH_HEADER = "HTTP_AUTHORIZATION"
    BEARER_PREFIX = "Bearer "
    API_KEY_PREFIX = "ApiKey "
    CLIENT_IP_HEADER = "HTTP_X_FORWARDED_FOR"
    CLIENT_UA_HEADER = "HTTP_USER_AGENT"

    def process_request(self, request):
        request.client_ip = self._extract_client_ip(request)
        request.client_user_agent = self._extract_user_agent(request)
        if getattr(request, "auth_method", "") in {"jwt", "mfa_pending", "api_key"}:
            return None
        header = request.META.get(self.AUTH_HEADER, "")
        if not header:
            return None
        if header.startswith(self.BEARER_PREFIX):
            self._authenticate_bearer(request)
        elif header.startswith(self.API_KEY_PREFIX):
            self._authenticate_api_key(request, header[len(self.API_KEY_PREFIX):].strip())
        return None

    def _authenticate_bearer(self, request):
        try:
            TenantAwareJWTAuthentication().authenticate(request)
        except (AuthenticationFailed, InvalidToken, TokenError):
            request.auth_error = getattr(request, "auth_error", None) or "invalid_token"

    def _authenticate_api_key(self, request, raw_key):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            request.auth_error = "tenant_context_missing"
            return
        key_hash = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
        key = APIKey.objects.for_tenant(tenant).by_key_hash(key_hash).alive().first()
        if key is None or not key.is_usable:
            request.auth_error = "api_key_invalid"
            return
        user = key.user
        if user is None or not user.can_authenticate:
            request.auth_error = "user_inactive"
            return
        key.mark_used(ip=request.client_ip)
        if is_platform_superadmin(user):
            context = build_platform_context(user, tenant=tenant)
            attach_access(request, user=user, context=context, auth_method="api_key")
            request.tenant_membership = None
            request.platform_admin = True
            return
        bind_tenant_user(request, user, tenant, auth_method="api_key")

    def _extract_client_ip(self, request):
        forwarded = request.META.get(self.CLIENT_IP_HEADER, "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "")

    def _extract_user_agent(self, request):
        return (request.META.get(self.CLIENT_UA_HEADER, "") or "")[:500]
