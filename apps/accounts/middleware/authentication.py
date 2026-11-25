from django.contrib.auth.models import AnonymousUser
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.models.api_key import APIKey
from apps.accounts.models.session import Session
from apps.accounts.models.user import User
from apps.accounts.services.authorization.rbac import AccessContext


class AccountAuthenticationMiddleware(MiddlewareMixin):
    AUTH_HEADER = "HTTP_AUTHORIZATION"
    BEARER_PREFIX = "Bearer "
    API_KEY_PREFIX = "ApiKey "
    CLIENT_IP_HEADER = "HTTP_X_FORWARDED_FOR"
    CLIENT_UA_HEADER = "HTTP_USER_AGENT"

    PUBLIC_PATH_PREFIXES = (
        "/api/v1/auth/",
        "/api/v1/health/",
        "/api/v1/schema/",
        "/api/v1/docs/",
        "/admin/",
        "/static/",
        "/media/",
    )

    def process_request(self, request):
        request.user = AnonymousUser()
        request.tenant = getattr(request, "tenant", None)
        request.session_id = ""
        request.auth_method = "anonymous"
        request.access_context = None
        request.actor = None
        request.client_ip = self._extract_client_ip(request)
        request.client_user_agent = self._extract_user_agent(request)
        header = request.META.get(self.AUTH_HEADER, "")
        if not header:
            return None
        if header.startswith(self.BEARER_PREFIX):
            self._authenticate_bearer(request, header[len(self.BEARER_PREFIX):].strip())
        elif header.startswith(self.API_KEY_PREFIX):
            self._authenticate_api_key(request, header[len(self.API_KEY_PREFIX):].strip())
        if request.access_context is not None:
            from apps.accounts.access.actor import ActorResolver
            ActorResolver.attach(request, actor=ActorResolver.resolve(request))
        return None

    def _authenticate_bearer(self, request, token):
        try:
            decoded = AccessToken(token)
        except TokenError:
            request.auth_error = "invalid_token"
            return
        if decoded.get("purpose") == "mfa":
            request.auth_method = "mfa_pending"
            request.mfa_token_payload = {"user_id": decoded.get("user_id"), "tenant_id": decoded.get("tenant_id")}
            return
        tenant = request.tenant
        if tenant is None:
            request.auth_error = "tenant_context_missing"
            return
        if str(decoded.get("tenant_id")) != str(tenant.id):
            request.auth_error = "tenant_mismatch"
            return
        session_id = decoded.get("session_id")
        session = Session.objects.for_tenant(tenant).filter(pk=session_id).first()
        if session is None or not session.is_active:
            request.auth_error = "session_invalid"
            return
        if session.token_jti != decoded.get("jti"):
            request.auth_error = "session_token_mismatch"
            return
        user = User.objects.filter(pk=decoded.get("user_id")).first()
        if user is None or not user.can_authenticate:
            request.auth_error = "user_inactive"
            return
        request.user = user
        request.session_id = str(session.id)
        request.auth_method = "jwt"
        if request.access_context is not None:
            from apps.accounts.access.actor import ActorResolver
            ActorResolver.attach(request, actor=ActorResolver.resolve(request))

    def _authenticate_api_key(self, request, raw_key):
        tenant = request.tenant
        if tenant is None:
            request.auth_error = "tenant_context_missing"
            return
        import hashlib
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
        request.user = user
        request.session_id = ""
        request.auth_method = "api_key"
        if request.access_context is not None:
            from apps.accounts.access.actor import ActorResolver
            ActorResolver.attach(request, actor=ActorResolver.resolve(request))

    def _build_access_context(self, *, user, tenant, session_id="", api_key=None):
        from apps.tenants.services.membership import MembershipService
        membership = MembershipService.get_active_membership(user=user, tenant=tenant)
        if membership is None:
            return None
        return AccessContext(
            user_id=str(user.id),
            tenant_id=str(tenant.id),
            membership_id=str(membership.id),
            role_codes=frozenset(membership.role_codes or ()),
            permission_codes=frozenset(membership.permission_codes or ()),
            is_tenant_owner=bool(getattr(membership, "is_owner", False)),
            is_tenant_admin=bool(getattr(membership, "is_admin", False)),
            is_platform_admin=bool(getattr(user, "is_staff", False) and user.user_type == "platform"),
            is_superuser=bool(getattr(user, "is_superuser", False)),
        )

    def _extract_client_ip(self, request):
        forwarded = request.META.get(self.CLIENT_IP_HEADER, "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "")

    def _extract_user_agent(self, request):
        return (request.META.get(self.CLIENT_UA_HEADER, "") or "")[:500]