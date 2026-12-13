import hashlib
import secrets

from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import PASSWORD_HISTORY_COUNT, PASSWORD_RESET_MAX_ATTEMPTS, PASSWORD_RESET_TOKEN_MAX_AGE, PasswordResetStatus
from apps.accounts.exceptions import CurrentPasswordIncorrectError, InvalidPasswordResetTokenError, PasswordReusedError, PasswordResetAlreadyUsedError, PasswordResetExpiredError, PasswordTooWeakError, TenantContextMissingError
from apps.accounts.models.password_history import PasswordHistory
from apps.accounts.models.password_reset import PasswordReset
from apps.accounts.models.user import User
from apps.accounts.validators import validate_password_not_similar_to_user, validate_password_strength


class PasswordService:
    @staticmethod
    @transaction.atomic
    def change_password(*, user, current_password, new_password, tenant=None):
        if not check_password(current_password, user.password):
            raise CurrentPasswordIncorrectError()
        PasswordService._validate_new_password(user=user, new_password=new_password)
        PasswordService._record_history(user=user, old_hash=user.password, reason="change", changed_by=user)
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        return {"changed": True}

    @staticmethod
    @transaction.atomic
    def set_password(*, user, new_password, changed_by=None, reason="admin_reset"):
        PasswordService._validate_new_password(user=user, new_password=new_password)
        PasswordService._record_history(user=user, old_hash=user.password, reason=reason, changed_by=changed_by or user)
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        return {"changed": True}

    @staticmethod
    @transaction.atomic
    def request_reset(*, email, ip_address=None, user_agent=""):
        cleaned = (email or "").strip().lower()
        user = User.objects.by_email(cleaned).first()
        if user is None:
            return {"requested": True}
        PasswordReset.objects.by_user(user).pending().update(status=PasswordResetStatus.REVOKED)
        raw_token = secrets.token_urlsafe(48)
        token_hash = PasswordService._hash_token(raw_token)
        reset = PasswordReset.objects.create(user=user, email=cleaned, token_hash=token_hash, expires_at=timezone.now() + timezone.timedelta(seconds=PASSWORD_RESET_TOKEN_MAX_AGE), ip_address=ip_address, user_agent=user_agent or "")
        return {"requested": True, "token": raw_token, "user": user, "reset_id": str(reset.id)}

    @staticmethod
    @transaction.atomic
    def confirm_reset(*, token, new_password, ip_address=None, user_agent=""):
        token_hash = PasswordService._hash_token(token or "")
        reset = PasswordReset.objects.by_token_hash(token_hash).first()
        if reset is None:
            raise InvalidPasswordResetTokenError()
        if reset.status == PasswordResetStatus.USED:
            raise PasswordResetAlreadyUsedError()
        if reset.status == PasswordResetStatus.REVOKED:
            raise InvalidPasswordResetTokenError(message="Reset token has been revoked.")
        if reset.expires_at <= timezone.now():
            reset.mark_expired()
            raise PasswordResetExpiredError()
        if reset.attempts >= PASSWORD_RESET_MAX_ATTEMPTS:
            reset.mark_revoked()
            raise InvalidPasswordResetTokenError(message="Too many attempts.")
        user = reset.user
        try:
            PasswordService._validate_new_password(user=user, new_password=new_password)
        except PasswordTooWeakError:
            reset.increment_attempts()
            raise
        PasswordService._record_history(user=user, old_hash=user.password, reason="reset", changed_by=user)
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        reset.mark_used()
        return {"reset": True, "user": user}

    @staticmethod
    def _validate_new_password(*, user, new_password):
        try:
            validate_password_strength(new_password)
            validate_password_not_similar_to_user(new_password, user=user)
        except Exception as exc:
            raise PasswordTooWeakError(details={"reason": str(exc)})
        recent = PasswordHistory.objects.by_user(user).alive().newest_first()[:PASSWORD_HISTORY_COUNT]
        for entry in recent:
            if check_password(new_password, entry.password_hash):
                raise PasswordReusedError()

    @staticmethod
    def _record_history(*, user, old_hash, reason, changed_by):
        PasswordHistory.objects.create(user=user, password_hash=old_hash, change_reason=reason, changed_by=changed_by)

    @staticmethod
    def _hash_token(token):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()