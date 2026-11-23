import hashlib
import secrets

from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import EMAIL_VERIFICATION_MAX_ATTEMPTS, EMAIL_VERIFICATION_RESEND_COOLDOWN, EMAIL_VERIFICATION_TOKEN_MAX_AGE, VerificationStatus
from apps.accounts.exceptions import EmailVerificationExpiredError, EmailVerificationResendTooSoonError, InvalidEmailVerificationTokenError, TenantContextMissingError
from apps.accounts.models.email_verification import EmailVerification
from apps.accounts.models.user import User


class EmailVerificationService:
    @staticmethod
    @transaction.atomic
    def issue(*, user=None, email=None, ip_address=None, user_agent=""):
        from apps.accounts.models.user import User
        if user is None and email:
            user = User.objects.by_email(email).first()
        if user is None:
            return {"sent": False, "reason": "user_not_found"}
        last = EmailVerification.objects.by_user(user).pending().newest_first().first()
        if last is not None and (timezone.now() - last.created_at).total_seconds() < EMAIL_VERIFICATION_RESEND_COOLDOWN:
            raise EmailVerificationResendTooSoonError()
        EmailVerification.objects.by_user(user).pending().update(status=VerificationStatus.REVOKED)
        raw_token = secrets.token_urlsafe(48)
        token_hash = EmailVerificationService._hash(raw_token)
        record = EmailVerification.objects.create(user=user, email=user.email, token_hash=token_hash, expires_at=timezone.now() + timezone.timedelta(seconds=EMAIL_VERIFICATION_TOKEN_MAX_AGE), ip_address=ip_address, user_agent=user_agent or "")
        return {"token": raw_token, "verification_id": str(record.id), "expires_at": record.expires_at, "user": user}

    @staticmethod
    @transaction.atomic
    def confirm(*, token, ip_address=None, user_agent=""):
        if not token:
            raise InvalidEmailVerificationTokenError()
        token_hash = EmailVerificationService._hash(token)
        record = EmailVerification.objects.by_token_hash(token_hash).first()
        if record is None:
            raise InvalidEmailVerificationTokenError()
        if record.status == VerificationStatus.VERIFIED:
            return {"verified": True, "user": record.user}
        if record.status == VerificationStatus.REVOKED:
            raise InvalidEmailVerificationTokenError(message="Token has been revoked.")
        if record.expires_at <= timezone.now():
            record.mark_expired()
            raise EmailVerificationExpiredError()
        if record.attempts >= EMAIL_VERIFICATION_MAX_ATTEMPTS:
            record.mark_revoked()
            raise InvalidEmailVerificationTokenError(message="Too many attempts.")
        user = record.user
        user.mark_email_verified()
        record.mark_verified()
        if user.status == "pending":
            user.status = "active"
            user.save(update_fields=["status", "updated_at"])
        return {"verified": True, "user": user, "verification_id": str(record.id)}

    @staticmethod
    def revoke_pending(*, user):
        return EmailVerification.objects.by_user(user).pending().update(status=VerificationStatus.REVOKED)

    @staticmethod
    def _hash(token):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()