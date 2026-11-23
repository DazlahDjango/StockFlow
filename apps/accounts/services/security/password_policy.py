from django.contrib.auth.hashers import check_password

from apps.accounts.constants import PASSWORD_HISTORY_COUNT
from apps.accounts.exceptions import PasswordReusedError, PasswordTooWeakError
from apps.accounts.models.password_history import PasswordHistory
from apps.accounts.validators import validate_password_not_similar_to_user, validate_password_strength


class PasswordPolicyService:
    @staticmethod
    def evaluate_strength(*, password, user=None):
        try:
            validate_password_strength(password)
            if user is not None:
                validate_password_not_similar_to_user(password, user=user)
        except Exception as exc:
            raise PasswordTooWeakError(details={"reason": str(exc)})
        return {"ok": True}

    @staticmethod
    def evaluate_reuse(*, user, new_password, history_count=PASSWORD_HISTORY_COUNT):
        recent = PasswordHistory.objects.by_user(user).alive().newest_first()[:history_count]
        for entry in recent:
            if check_password(new_password, entry.password_hash):
                raise PasswordReusedError(details={"history_count": history_count})
        return {"ok": True}

    @staticmethod
    def evaluate_all(*, user, new_password, history_count=PASSWORD_HISTORY_COUNT):
        PasswordPolicyService.evaluate_strength(password=new_password, user=user)
        PasswordPolicyService.evaluate_reuse(user=user, new_password=new_password, history_count=history_count)
        return {"ok": True}

    @staticmethod
    def record_history(*, user, old_hash, reason, changed_by=None):
        return PasswordHistory.objects.create(user=user, password_hash=old_hash, change_reason=reason, changed_by=changed_by)