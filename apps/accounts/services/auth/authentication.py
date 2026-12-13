from django.contrib.auth import authenticate
from django.db import transaction
from django.utils import timezone

from apps.accounts.access.platform import is_platform_operator
from apps.accounts.constants import LOGIN_ATTEMPT_LOCKOUT_DURATION, LOGIN_ATTEMPT_LOCKOUT_WINDOW, LOGIN_ATTEMPT_MAX_FAILURES, LoginAttemptResult, SessionRevokeReason, TokenScope, UserStatus
from apps.accounts.exceptions import AccountArchivedError, AccountInactiveError, AccountLockedError, AccountSuspendedError, AccountUnverifiedError, InvalidCredentialsError, MFARequiredError, TenantContextMissingError
from apps.accounts.models.login_attempt import LoginAttempt
from apps.accounts.models.session import Session
from apps.accounts.models.user import User
from apps.accounts.services.auth.jwt import JWTService
from apps.accounts.services.auth.mfa import MFAService
from apps.accounts.services.auth.session import SessionService
from apps.tenants.access.resolver import resolve_membership


class AuthenticationService:
    @staticmethod
    def login(*, email, password, tenant=None, ip_address=None, user_agent="", device_id=""):
        if tenant is None:
            raise TenantContextMissingError()
        cleaned_email = (email or "").strip().lower()
        if not cleaned_email or not password:
            AuthenticationService._record_attempt(email=cleaned_email, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="missing_credentials")
            raise InvalidCredentialsError()
        user = User.objects.by_email(cleaned_email).first()
        if user is None:
            AuthenticationService._record_attempt(email=cleaned_email, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="user_not_found")
            raise InvalidCredentialsError()
        if user.status == UserStatus.SUSPENDED:
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.SUSPENDED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="suspended")
            raise AccountSuspendedError()
        if user.status == UserStatus.ARCHIVED:
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.INACTIVE, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="archived")
            raise AccountArchivedError()
        if not user.is_active:
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.INACTIVE, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="inactive")
            raise AccountInactiveError()
        if user.is_locked:
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.LOCKED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="locked")
            raise AccountLockedError(details={"locked_until": user.locked_until.isoformat()})
        if not user.is_email_verified:
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.UNVERIFIED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="unverified")
            raise AccountUnverifiedError()
        authenticated = authenticate(request=None, username=cleaned_email, password=password)
        if authenticated is None:
            user.record_failed_login(max_failures=LOGIN_ATTEMPT_MAX_FAILURES, lockout_duration_seconds=LOGIN_ATTEMPT_LOCKOUT_DURATION)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="bad_password")
            raise InvalidCredentialsError(details={"failed_attempts": user.failed_login_count, "locked": user.is_locked})
        AuthenticationService._require_tenant_membership(
            user=user,
            tenant=tenant,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
        )
        if user.is_mfa_enabled:
            mfa_token = JWTService.issue_mfa_token(user=user, tenant=tenant)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.SUCCESS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="mfa_pending")
            return {"mfa_required": True, "mfa_token": mfa_token, "user": user}
        with transaction.atomic():
            session = SessionService.create_session(user=user, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
            tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
            user.record_login(ip=ip_address)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.SUCCESS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="")
            return {"mfa_required": False, "tokens": tokens, "session": session, "user": user}

    @staticmethod
    def login_platform(*, email, password, ip_address=None, user_agent="", device_id=""):
        cleaned_email = (email or "").strip().lower()
        if not cleaned_email or not password:
            AuthenticationService._record_attempt(email=cleaned_email, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="missing_credentials")
            raise InvalidCredentialsError()
        user = User.objects.by_email(cleaned_email).first()
        if user is None or not is_platform_operator(user):
            AuthenticationService._record_attempt(email=cleaned_email, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="user_not_found")
            raise InvalidCredentialsError()
        AuthenticationService._reject_inactive(user, cleaned_email, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
        authenticated = authenticate(request=None, username=cleaned_email, password=password)
        if authenticated is None:
            user.record_failed_login(max_failures=LOGIN_ATTEMPT_MAX_FAILURES, lockout_duration_seconds=LOGIN_ATTEMPT_LOCKOUT_DURATION)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.INVALID_CREDENTIALS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="bad_password")
            raise InvalidCredentialsError(details={"failed_attempts": user.failed_login_count, "locked": user.is_locked})
        if user.is_mfa_enabled:
            mfa_token = JWTService.issue_mfa_token(user=user, tenant=None)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.SUCCESS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="mfa_pending")
            return {"mfa_required": True, "mfa_token": mfa_token, "user": user}
        with transaction.atomic():
            session = SessionService.create_platform_session(user=user, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
            tokens = JWTService.issue_platform_tokens(user=user, session=session)
            user.record_login(ip=ip_address)
            AuthenticationService._record_attempt(email=cleaned_email, user=user, result=LoginAttemptResult.SUCCESS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="")
            return {"mfa_required": False, "tokens": tokens, "session": session, "user": user}

    @staticmethod
    def verify_mfa(*, mfa_token, code, tenant=None, ip_address=None, user_agent="", device_id=""):
        payload = JWTService.decode_mfa_token(mfa_token)
        user = User.objects.filter(pk=payload["user_id"]).first()
        if user is None:
            raise InvalidCredentialsError()
        if payload.get("scope") == TokenScope.PLATFORM:
            if tenant is not None or not is_platform_operator(user):
                raise InvalidCredentialsError()
            AuthenticationService._reject_inactive(
                user,
                user.email,
                tenant=None,
                ip_address=ip_address,
                user_agent=user_agent,
                device_id=device_id,
            )
            return AuthenticationService._complete_platform_mfa(user=user, code=code, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
        if tenant is None:
            raise TenantContextMissingError()
        if not user.is_mfa_enabled:
            raise InvalidCredentialsError()
        if str(payload.get("tenant_id") or "") != str(tenant.id):
            raise InvalidCredentialsError()
        AuthenticationService._reject_inactive(
            user,
            user.email,
            tenant=tenant,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
        )
        AuthenticationService._require_tenant_membership(
            user=user,
            tenant=tenant,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
        )
        with transaction.atomic():
            if MFAService.verify_code(user=user, tenant=tenant, code=code):
                session = SessionService.create_session(user=user, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
                tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
                user.record_login(ip=ip_address)
                AuthenticationService._record_attempt(email=user.email, user=user, result=LoginAttemptResult.SUCCESS, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="")
                return {"tokens": tokens, "session": session, "user": user}
        user.record_failed_login(max_failures=LOGIN_ATTEMPT_MAX_FAILURES, lockout_duration_seconds=LOGIN_ATTEMPT_LOCKOUT_DURATION)
        AuthenticationService._record_attempt(email=user.email, user=user, result=LoginAttemptResult.INVALID_MFA, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="invalid_mfa")
        raise InvalidCredentialsError(message="Invalid MFA code.", code="invalid_mfa")

    @staticmethod
    @transaction.atomic
    def logout(*, user, session_id, tenant=None, reason=SessionRevokeReason.USER_LOGOUT):
        if tenant is None and not is_platform_operator(user):
            raise TenantContextMissingError()
        session = SessionService.get_session(user=user, tenant=tenant, session_id=session_id)
        if session is None:
            return {"logged_out": False}
        if reason == SessionRevokeReason.USER_LOGOUT:
            session.logout()
        else:
            session.revoke(reason=reason)
        return {"logged_out": True, "session_id": str(session.id)}

    @staticmethod
    def check_lockout(*, email, tenant=None):
        if tenant is None:
            raise TenantContextMissingError()
        cutoff = timezone.now() - timezone.timedelta(seconds=LOGIN_ATTEMPT_LOCKOUT_WINDOW)
        failures = LoginAttempt.objects.by_email(email).failed().filter(created_at__gte=cutoff).count()
        return {"locked": failures >= LOGIN_ATTEMPT_MAX_FAILURES, "failure_count": failures, "window_seconds": LOGIN_ATTEMPT_LOCKOUT_WINDOW}

    @staticmethod
    def _reject_inactive(user, email, *, tenant, ip_address, user_agent, device_id):
        if user.status == UserStatus.SUSPENDED:
            AuthenticationService._record_attempt(email=email, user=user, result=LoginAttemptResult.SUSPENDED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="suspended")
            raise AccountSuspendedError()
        if user.status == UserStatus.ARCHIVED:
            AuthenticationService._record_attempt(email=email, user=user, result=LoginAttemptResult.INACTIVE, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="archived")
            raise AccountArchivedError()
        if not user.is_active:
            AuthenticationService._record_attempt(email=email, user=user, result=LoginAttemptResult.INACTIVE, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="inactive")
            raise AccountInactiveError()
        if user.is_locked:
            AuthenticationService._record_attempt(email=email, user=user, result=LoginAttemptResult.LOCKED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="locked")
            raise AccountLockedError(details={"locked_until": user.locked_until.isoformat()})
        if not user.is_email_verified:
            AuthenticationService._record_attempt(email=email, user=user, result=LoginAttemptResult.UNVERIFIED, tenant=tenant, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="unverified")
            raise AccountUnverifiedError()

    @staticmethod
    def _require_tenant_membership(*, user, tenant, ip_address, user_agent, device_id):
        if resolve_membership(user, tenant) is not None:
            return
        AuthenticationService._record_attempt(
            email=user.email,
            user=user,
            result=LoginAttemptResult.INVALID_CREDENTIALS,
            tenant=tenant,
            ip_address=ip_address,
            user_agent=user_agent,
            device_id=device_id,
            failure_reason="tenant_membership_required",
        )
        raise InvalidCredentialsError()

    @staticmethod
    def _complete_platform_mfa(*, user, code, ip_address, user_agent, device_id):
        if not user.is_mfa_enabled:
            raise InvalidCredentialsError()
        with transaction.atomic():
            if MFAService.verify_code(user=user, tenant=None, code=code):
                session = SessionService.create_platform_session(user=user, ip_address=ip_address, user_agent=user_agent, device_id=device_id)
                tokens = JWTService.issue_platform_tokens(user=user, session=session)
                user.record_login(ip=ip_address)
                AuthenticationService._record_attempt(email=user.email, user=user, result=LoginAttemptResult.SUCCESS, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="")
                return {"tokens": tokens, "session": session, "user": user}
        user.record_failed_login(max_failures=LOGIN_ATTEMPT_MAX_FAILURES, lockout_duration_seconds=LOGIN_ATTEMPT_LOCKOUT_DURATION)
        AuthenticationService._record_attempt(email=user.email, user=user, result=LoginAttemptResult.INVALID_MFA, tenant=None, ip_address=ip_address, user_agent=user_agent, device_id=device_id, failure_reason="invalid_mfa")
        raise InvalidCredentialsError(message="Invalid MFA code.", code="invalid_mfa")

    @staticmethod
    def _record_attempt(*, email, result, tenant, ip_address=None, user_agent="", device_id="", user=None, failure_reason=""):
        LoginAttempt.objects.create(email=email, user=user, result=result, ip_address=ip_address, user_agent=user_agent or "", device_id=device_id or "", failure_reason=failure_reason or "", metadata={"tenant_id": str(tenant.id) if tenant else None})