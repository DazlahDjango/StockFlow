
import uuid

from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import (
    SESSION_ABSOLUTE_TIMEOUT,
    SESSION_IDLE_TIMEOUT,
    SessionRevokeReason,
    SessionStatus,
)
from apps.accounts.exceptions import (
    SessionNotFoundError,
    SessionRevokedError,
    TenantContextMissingError,
)
from apps.accounts.models.session import Session


class SessionService:
    @staticmethod
    @transaction.atomic
    def create_session(*, user, tenant, ip_address=None, user_agent="", device_id=""):
        if tenant is None:
            raise TenantContextMissingError()

        return SessionService._create(
            user=user,
            tenant=tenant,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
        )

    @staticmethod
    @transaction.atomic
    def create_platform_session(*, user, ip_address=None, user_agent="", device_id=""):
        if not getattr(user, "is_platform_operator", False):
            raise TenantContextMissingError()

        return SessionService._create(
            user=user,
            tenant=None,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
        )

    @staticmethod
    def _create(*, user, tenant, ip_address=None, user_agent="", device_id=""):
        now = timezone.now()

        return Session.objects.create(
            tenant=tenant,
            user=user,
            token_jti=f"pending-{uuid.uuid4()}",
            status=SessionStatus.ACTIVE,
            ip_address=ip_address,
            user_agent=user_agent or "",
            device_id=device_id or "",
            issued_at=now,
            last_activity_at=now,
            expires_at=now + timezone.timedelta(
                seconds=SESSION_ABSOLUTE_TIMEOUT
            ),
        )

    @staticmethod
    def get_session(*, user, tenant, session_id):
        if tenant is None:
            return (
                Session.objects.platform()
                .by_user(user)
                .filter(pk=session_id)
                .first()
            )

        return (
            Session.objects.for_tenant(tenant)
            .by_user(user)
            .filter(pk=session_id)
            .first()
        )

    @staticmethod
    @transaction.atomic
    def revoke_session(
        *,
        user,
        tenant,
        session_id,
        reason=SessionRevokeReason.USER_REVOKED,
    ):
        session = SessionService.get_session(
            user=user,
            tenant=tenant,
            session_id=session_id,
        )

        if session is None:
            raise SessionNotFoundError()

        session.revoke(reason=reason)
        return session

    @staticmethod
    @transaction.atomic
    def revoke_all(
        *,
        user,
        tenant,
        exclude_session_id=None,
        reason=SessionRevokeReason.SECURITY_EVENT,
    ):
        if tenant is None:
            active = Session.objects.platform().by_user(user).active()
        else:
            active = Session.objects.for_tenant(tenant).by_user(user).active()

        if exclude_session_id is not None:
            active = active.exclude(pk=exclude_session_id)

        count = 0

        for session in active:
            session.revoke(reason=reason)
            count += 1

        return count

    @staticmethod
    def validate_session(*, tenant, session_id):
        if tenant is None:
            raise TenantContextMissingError()

        session = (
            Session.objects.for_tenant(tenant)
            .filter(pk=session_id)
            .first()
        )

        if session is None:
            raise SessionNotFoundError()

        if not session.is_active:
            raise SessionRevokedError()

        return session

    @staticmethod
    def idle_expired_sessions(*, tenant):
        if tenant is None:
            raise TenantContextMissingError()

        cutoff = timezone.now() - timezone.timedelta(
            seconds=SESSION_IDLE_TIMEOUT
        )

        return (
            Session.objects.for_tenant(tenant)
            .active()
            .filter(last_activity_at__lt=cutoff)
        )

    @staticmethod
    @transaction.atomic
    def touch_activity(*, tenant, session_id):
        session = SessionService.validate_session(
            tenant=tenant,
            session_id=session_id,
        )

        session.touch_activity()
        return session

    @staticmethod
    @transaction.atomic
    def cleanup_expired(*, tenant):
        if tenant is None:
            raise TenantContextMissingError()

        now = timezone.now()

        return Session.objects.for_tenant(tenant).filter(
            expires_at__lte=now,
            status=SessionStatus.ACTIVE,
        ).update(
            status=SessionStatus.EXPIRED,
        )
