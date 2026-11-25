from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import PasswordResetStatus, UserStatus, UserType
from apps.accounts.exceptions import EmailAlreadyExistsError, PasswordTooWeakError, UsernameAlreadyExistsError, ValidationError
from apps.accounts.models.user import User
from apps.accounts.services.registration.email_verification import EmailVerificationService
from apps.accounts.validators import validate_email, validate_password_strength, validate_username


class UserRegistrationService:
    @staticmethod
    @transaction.atomic
    def register(*, email, username, password, first_name="", last_name="", phone_number="", user_type=UserType.TENANT, ip_address=None, user_agent=""):
        from apps.accounts.tasks.email.verification import send_verification_email
        cleaned_email = validate_email(email)
        cleaned_username = (username or "").strip().lower()
        validate_username(cleaned_username)
        if User.all_objects.by_email(cleaned_email).exists():
            raise EmailAlreadyExistsError()
        if User.all_objects.by_username(cleaned_username).exists():
            raise UsernameAlreadyExistsError()
        try:
            validate_password_strength(password)
        except Exception as exc:
            raise PasswordTooWeakError(details={"reason": str(exc)})
        user = User.objects.create_user(email=cleaned_email, password=password, username=cleaned_username, first_name=first_name or "", last_name=last_name or "", phone_number=phone_number or "", user_type=user_type, status=UserStatus.PENDING, is_active=True, is_email_verified=False)
        issue_result = EmailVerificationService.issue(user=user, ip_address=ip_address, user_agent=user_agent)
        if issue_result.get("token") and issue_result.get("verification_id"):
            send_verification_email.delay(str(user.id), str(issue_result["verification_id"]), issue_result["token"])
        return {"user": user, "requires_email_verification": True}

    @staticmethod
    @transaction.atomic
    def resend_verification(*, email, ip_address=None, user_agent=""):
        cleaned_email = validate_email(email)
        user = User.objects.by_email(cleaned_email).first()
        if user is None or user.is_email_verified:
            return {"sent": False}
        EmailVerificationService.issue(user=user, ip_address=ip_address, user_agent=user_agent)
        return {"sent": True}

    @staticmethod
    @transaction.atomic
    def complete_registration(*, user):
        if user.status == UserStatus.PENDING:
            user.status = UserStatus.ACTIVE
            user.save(update_fields=["status", "updated_at"])
        return user