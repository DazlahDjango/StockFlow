from django.core.exceptions import ValidationError
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.accounts.access.platform import attach_access, build_platform_context, is_platform_superadmin
from apps.accounts.constants import TokenScope, UserType
from apps.accounts.models.session import Session
from apps.accounts.models.user import User
from apps.accounts.services.authorization.rbac import AccessContext
from apps.tenants.access.resolver import resolve_membership
from apps.tenants.constants import ADMIN_ROLES, OWNER_ROLES


class TenantAwareJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        header = self.get_header(request)
        if header is None:
            return None
        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None
        validated = self.get_validated_token(raw_token)
        if validated.get("purpose") == "mfa":
            request.auth_method = "mfa_pending"
            request.mfa_token_payload = {
                "user_id": validated.get("user_id"),
                "tenant_id": validated.get("tenant_id") or "",
                "scope": validated.get("scope") or TokenScope.TENANT,
            }
            return None
        user = self.get_user(validated)
        if not getattr(user, "can_authenticate", False):
            raise AuthenticationFailed("user_inactive")
        if validated.get("scope") == TokenScope.PLATFORM:
            return self._authenticate_platform(request, user, validated)
        return self._authenticate_tenant(request, user, validated)

    def _authenticate_platform(self, request, user, validated):
        if not is_platform_superadmin(user):
            raise AuthenticationFailed("invalid_token")
        session = self._load_session(Session.objects.platform(), validated, user)
        tenant = getattr(request, "tenant", None)
        context = build_platform_context(user, tenant=tenant, session_id=str(session.id))
        attach_access(request, user=user, context=context, session=session)
        return user, validated

    def _authenticate_tenant(self, request, user, validated):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise AuthenticationFailed("tenant_context_missing")
        if str(validated.get("tenant_id") or "") != str(tenant.id):
            raise AuthenticationFailed("tenant_mismatch")
        if getattr(user, "user_type", "") == UserType.PLATFORM and is_platform_superadmin(user):
            raise AuthenticationFailed("tenant_mismatch")
        session = self._load_session(Session.objects.for_tenant(tenant), validated, user)
        bind_tenant_user(request, user, tenant, session=session, auth_method="jwt")
        return user, validated

    def _load_session(self, queryset, validated, user):
        session_id = validated.get("session_id")
        if not session_id:
            raise AuthenticationFailed("session_invalid")
        try:
            session = queryset.filter(pk=session_id).first()
        except (ValueError, TypeError, ValidationError):
            raise AuthenticationFailed("session_invalid")
        if session is None or not session.is_active:
            raise AuthenticationFailed("session_invalid")
        if session.token_jti != validated.get("jti"):
            raise AuthenticationFailed("session_token_mismatch")
        if str(session.user_id) != str(user.id):
            raise AuthenticationFailed("session_invalid")
        return session


def bind_tenant_user(request, user, tenant, *, session=None, auth_method="jwt"):
    membership = resolve_membership(user, tenant)
    role = getattr(membership, "role", "") or ""
    permission_codes = _resolve_membership_permission_codes(tenant, role)
    is_owner = bool(membership is not None and (role in OWNER_ROLES or getattr(tenant, "owner_id", None) == user.id))
    context = AccessContext(
        user_id=str(user.id),
        tenant_id=str(tenant.id),
        membership_id=str(membership.id) if membership is not None else "",
        role_codes=frozenset({role}) if role else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=is_owner,
        is_tenant_admin=bool(is_owner or (membership is not None and role in ADMIN_ROLES)),
        is_platform_admin=False,
        is_superuser=bool(user.is_superuser),
    )
    request.tenant = tenant
    request.tenant_membership = membership
    attach_access(request, user=user, context=context, session=session, auth_method=auth_method)
    return user


def _resolve_membership_permission_codes(tenant, role_code):
    if tenant is None or not role_code:
        return frozenset()

    from apps.accounts.models.role import Role

    role = (
        Role.objects.for_tenant(tenant)
        .by_code(role_code)
        .active()
        .alive()
        .first()
    )
    if role is None:
        return frozenset()
    return frozenset(
        role.permissions.filter(is_active=True, is_deleted=False).values_list("code", flat=True)
    )


def load_user(user_id):
    if not user_id:
        return None
    try:
        return User.objects.filter(pk=user_id).first()
    except (ValueError, TypeError, ValidationError):
        return None
