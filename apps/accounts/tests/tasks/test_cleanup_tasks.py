import pytest
from datetime import timedelta
from django.utils import timezone

from apps.accounts.constants import SessionStatus, VerificationStatus, APIKeyStatus
from apps.accounts.models import Session, EmailVerification, PasswordReset, APIKey
from apps.accounts.tasks.cleanup.sessions import cleanup_expired_sessions
from apps.accounts.tasks.cleanup.login_attempts import cleanup_old_login_attempts
from apps.accounts.tasks.cleanup.email_verifications import cleanup_expired_email_verifications
from apps.accounts.tasks.cleanup.password_resets import cleanup_expired_password_resets
from apps.accounts.tasks.cleanup.api_keys import cleanup_expired_api_keys
from apps.accounts.tests.factories import UserFactory, SessionFactory

pytestmark = pytest.mark.django_db


class TestSessionCleanup:
    def test_expires_inactive_sessions(self, tenant):
        user = UserFactory()
        expired = Session.objects.create(
            tenant=tenant,
            user=user,
            token_jti="old-jti",
            refresh_jti="old-refresh",
            status=SessionStatus.ACTIVE,
            expires_at=timezone.now() - timedelta(hours=1),
        )
        result = cleanup_expired_sessions.apply().get()
        expired.refresh_from_db()
        assert expired.status == SessionStatus.EXPIRED
        assert result["expired"] >= 1


class TestLoginAttemptCleanup:
    def test_purges_old_attempts(self):
        from apps.accounts.models import LoginAttempt
        from apps.accounts.constants import LoginAttemptResult

        old_attempt = LoginAttempt.objects.create(
            email="old@test.local",
            result=LoginAttemptResult.INVALID_CREDENTIALS,
        )
        old_attempt.created_at = timezone.now() - timedelta(days=180)
        old_attempt.save(update_fields=["created_at"])

        result = cleanup_old_login_attempts.apply().get()
        assert LoginAttempt.objects.filter(pk=old_attempt.pk).exists() is False
        assert result["purged"] >= 1


class TestEmailVerificationCleanup:
    def test_marks_expired_and_purges_old(self):
        user = UserFactory(is_email_verified=False)
        ev = EmailVerification.objects.create(
            user=user,
            email=user.email,
            token_hash="test-hash",
            status=VerificationStatus.PENDING,
            expires_at=timezone.now() - timedelta(hours=1),
        )
        result = cleanup_expired_email_verifications.apply().get()
        ev.refresh_from_db()
        assert ev.status == VerificationStatus.EXPIRED


class TestPasswordResetCleanup:
    def test_marks_expired(self):
        user = UserFactory()
        pr = PasswordReset.objects.create(
            user=user,
            email=user.email,
            token_hash="test-hash",
            status="pending",
            expires_at=timezone.now() - timedelta(hours=1),
        )
        result = cleanup_expired_password_resets.apply().get()
        pr.refresh_from_db()
        assert pr.status == "expired"


class TestAPIKeyCleanup:
    def test_marks_expired_keys(self, tenant):
        user = UserFactory()
        key = APIKey.objects.create(
            tenant=tenant,
            user=user,
            name="old",
            prefix="old",
            key_hash="old-hash",
            status=APIKeyStatus.ACTIVE,
            expires_at=timezone.now() - timedelta(hours=1),
        )
        result = cleanup_expired_api_keys.apply(kwargs={"tenant_id": str(tenant.id)}).get()
        key.refresh_from_db()
        assert key.status == APIKeyStatus.EXPIRED
        assert result["expired"] >= 1