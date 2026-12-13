import uuid

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.accounts.constants import SessionRevokeReason, SessionStatus, TokenScope
from apps.accounts.exceptions import InvalidTokenError, TokenExpiredError, TokenRevokedError
from apps.accounts.models.session import Session


class JWTService:
    @staticmethod
    def _stamp(token, *, user, session, scope, tenant=None):
        token["user_id"] = str(user.id)
        token["session_id"] = str(session.id)
        token["scope"] = scope
        token["jti"] = str(uuid.uuid4())
        if tenant is not None:
            token["tenant_id"] = str(tenant.id)
        return token

    @staticmethod
    def _pair(*, user, session, scope, tenant=None):
        access = JWTService._stamp(AccessToken(), user=user, session=session, scope=scope, tenant=tenant)
        refresh = JWTService._stamp(RefreshToken(), user=user, session=session, scope=scope, tenant=tenant)
        session.token_jti = access["jti"]
        session.refresh_jti = refresh["jti"]
        session.save(update_fields=["token_jti", "refresh_jti", "updated_at"])
        return {"access": str(access), "refresh": str(refresh), "token_type": "Bearer", "expires_in": int(access["exp"] - access["iat"])}

    @staticmethod
    def issue_tokens(*, user, tenant, session):
        return JWTService._pair(user=user, session=session, scope=TokenScope.TENANT, tenant=tenant)

    @staticmethod
    def issue_platform_tokens(*, user, session):
        return JWTService._pair(user=user, session=session, scope=TokenScope.PLATFORM, tenant=None)

    @staticmethod
    def issue_mfa_token(*, user, tenant=None):
        token = AccessToken()
        token["user_id"] = str(user.id)
        token["purpose"] = "mfa"
        token["scope"] = TokenScope.PLATFORM if tenant is None else TokenScope.TENANT
        if tenant is not None:
            token["tenant_id"] = str(tenant.id)
        token.set_exp(lifetime=timezone.timedelta(minutes=10))
        return str(token)

    @staticmethod
    def decode_mfa_token(token):
        try:
            decoded = AccessToken(token)
        except TokenError as exc:
            raise InvalidTokenError(message=str(exc))
        if decoded.get("purpose") != "mfa":
            raise InvalidTokenError(message="Token is not an MFA token.")
        return {"user_id": decoded["user_id"], "tenant_id": decoded.get("tenant_id") or "", "scope": decoded.get("scope") or TokenScope.TENANT}

    @staticmethod
    @transaction.atomic
    def refresh_tokens(*, refresh_token, tenant=None):
        try:
            old = RefreshToken(refresh_token)
        except TokenError as exc:
            message = str(exc).lower()
            if "expired" in message:
                raise TokenExpiredError()
            raise InvalidTokenError(message=str(exc))
        if old.get("scope") == TokenScope.PLATFORM:
            return JWTService._refresh_platform(old)
        if tenant is None:
            from apps.accounts.exceptions import TenantContextMissingError
            raise TenantContextMissingError()
        session = Session.objects.select_for_update().for_tenant(tenant).by_refresh_jti(old["jti"]).first()
        if session is None or session.status != SessionStatus.ACTIVE or not session.is_active:
            raise TokenRevokedError()
        user_id = old["user_id"]
        from apps.accounts.models.user import User
        user = User.objects.filter(pk=user_id).first()
        if user is None or not user.can_authenticate:
            raise TokenRevokedError()
        from apps.tenants.access.resolver import resolve_membership
        if resolve_membership(user, tenant) is None:
            raise TokenRevokedError()
        session.last_activity_at = timezone.now()
        session.save(update_fields=["last_activity_at", "updated_at"])
        return JWTService._pair(user=user, session=session, scope=TokenScope.TENANT, tenant=tenant)

    @staticmethod
    def _refresh_platform(old):
        session = Session.objects.select_for_update().platform().by_refresh_jti(old["jti"]).first()
        if session is None or session.status != SessionStatus.ACTIVE or not session.is_active:
            raise TokenRevokedError()
        from apps.accounts.models.user import User
        user = User.objects.filter(pk=old["user_id"]).first()
        if user is None or not getattr(user, "is_platform_superadmin", False):
            raise TokenRevokedError()
        session.last_activity_at = timezone.now()
        session.save(update_fields=["last_activity_at", "updated_at"])
        return JWTService._pair(user=user, session=session, scope=TokenScope.PLATFORM, tenant=None)

    @staticmethod
    @transaction.atomic
    def blacklist_refresh(*, refresh_token):
        try:
            token = RefreshToken(refresh_token)
        except TokenError:
            return False
        session = Session.objects.select_for_update().filter(
            pk=token.get("session_id"),
            refresh_jti=token["jti"],
        ).first()
        if session is None:
            return False
        session.refresh_jti = ""
        session.save(update_fields=["refresh_jti", "updated_at"])
        return True

    @staticmethod
    @transaction.atomic
    def revoke_all_user_sessions(*, user, tenant, reason=SessionRevokeReason.SECURITY_EVENT):
        if tenant is None:
            active = Session.objects.platform().by_user(user).active()
        else:
            active = Session.objects.for_tenant(tenant).by_user(user).active()
        sessions = list(active.select_for_update())
        for session in sessions:
            session.revoke(reason=reason)
        return len(sessions)