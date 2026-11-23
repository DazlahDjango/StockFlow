import uuid

from django.conf import settings
from django.utils import timezone
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.accounts.constants import SessionRevokeReason, SessionStatus
from apps.accounts.exceptions import InvalidTokenError, TokenExpiredError, TokenRevokedError
from apps.accounts.models.session import Session


class JWTService:
    @staticmethod
    def issue_tokens(*, user, tenant, session):
        access = AccessToken()
        refresh = RefreshToken()
        access["user_id"] = str(user.id)
        access["tenant_id"] = str(tenant.id)
        access["session_id"] = str(session.id)
        access["jti"] = str(uuid.uuid4())
        refresh["user_id"] = str(user.id)
        refresh["tenant_id"] = str(tenant.id)
        refresh["session_id"] = str(session.id)
        refresh["jti"] = str(uuid.uuid4())
        session.token_jti = access["jti"]
        session.refresh_jti = refresh["jti"]
        session.save(update_fields=["token_jti", "refresh_jti", "updated_at"])
        return {"access": str(access), "refresh": str(refresh), "token_type": "Bearer", "expires_in": int(access["exp"] - access["iat"])}

    @staticmethod
    def issue_mfa_token(*, user, tenant):
        token = AccessToken()
        token["user_id"] = str(user.id)
        token["tenant_id"] = str(tenant.id)
        token["purpose"] = "mfa"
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
        return {"user_id": decoded["user_id"], "tenant_id": decoded["tenant_id"]}

    @staticmethod
    def refresh_tokens(*, refresh_token, tenant):
        try:
            old = RefreshToken(refresh_token)
        except TokenError as exc:
            message = str(exc).lower()
            if "expired" in message:
                raise TokenExpiredError()
            raise InvalidTokenError(message=str(exc))
        session = Session.objects.for_tenant(tenant).by_refresh_jti(old["jti"]).first()
        if session is None or session.status != SessionStatus.ACTIVE or not session.is_active:
            raise TokenRevokedError()
        user_id = old["user_id"]
        from apps.accounts.models.user import User
        user = User.objects.filter(pk=user_id).first()
        if user is None or not user.can_authenticate:
            raise TokenRevokedError()
        old.blacklist()
        access = AccessToken()
        refresh = RefreshToken()
        access["user_id"] = str(user.id)
        access["tenant_id"] = str(tenant.id)
        access["session_id"] = str(session.id)
        access["jti"] = str(uuid.uuid4())
        refresh["user_id"] = str(user.id)
        refresh["tenant_id"] = str(tenant.id)
        refresh["session_id"] = str(session.id)
        refresh["jti"] = str(uuid.uuid4())
        session.token_jti = access["jti"]
        session.refresh_jti = refresh["jti"]
        session.last_activity_at = timezone.now()
        session.save(update_fields=["token_jti", "refresh_jti", "last_activity_at", "updated_at"])
        return {"access": str(access), "refresh": str(refresh), "token_type": "Bearer", "expires_in": int(access["exp"] - access["iat"])}

    @staticmethod
    def blacklist_refresh(*, refresh_token):
        try:
            token = RefreshToken(refresh_token)
        except TokenError:
            return
        token.blacklist()

    @staticmethod
    def revoke_all_user_sessions(*, user, tenant, reason=SessionRevokeReason.SECURITY_EVENT):
        active = Session.objects.for_tenant(tenant).by_user(user).active()
        for session in active:
            session.revoke(reason=reason)
        return active.count()