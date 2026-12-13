import pytest
from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.exceptions import (
    EmailVerificationExpiredError,
    EmailVerificationResendTooSoonError,
    InvalidEmailVerificationTokenError,
)
from apps.accounts.models import EmailVerification
from apps.accounts.services.registration.email_verification import EmailVerificationService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestIssue:
    def test_issue_creates_pending_record(self):
        user = UserFactory(is_email_verified=False)
        result = EmailVerificationService.issue(user=user)
        assert result["token"]
        assert EmailVerification.objects.by_user(user).pending().exists()

    def test_issue_by_email_noop_when_missing(self):
        result = EmailVerificationService.issue(email="ghost@x.com")
        assert result["sent"] is False

    def test_issue_enforces_cooldown(self):
        user = UserFactory(is_email_verified=False)
        EmailVerificationService.issue(user=user)
        with pytest.raises(EmailVerificationResendTooSoonError):
            EmailVerificationService.issue(user=user)


class TestConfirm:
    def test_confirm_with_valid_token_marks_verified(self):
        user = UserFactory(is_email_verified=False, status="pending")
        result = EmailVerificationService.issue(user=user)
        confirm = EmailVerificationService.confirm(token=result["token"])
        assert confirm["verified"] is True
        user.refresh_from_db()
        assert user.is_email_verified is True
        assert user.status == "active"

    def test_confirm_with_invalid_token_raises(self):
        with pytest.raises(InvalidEmailVerificationTokenError):
            EmailVerificationService.confirm(token="garbage")

    def test_confirm_with_expired_token_raises(self):
        user = UserFactory(is_email_verified=False)
        result = EmailVerificationService.issue(user=user)
        record = EmailVerification.objects.get(pk=result["verification_id"])
        record.expires_at = timezone.now() - timezone.timedelta(hours=1)
        record.save()
        with pytest.raises(EmailVerificationExpiredError):
            EmailVerificationService.confirm(token=result["token"])