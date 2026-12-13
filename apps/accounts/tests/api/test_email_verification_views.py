import pytest
from unittest.mock import patch

from apps.accounts.services.registration.email_verification import EmailVerificationService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestEmailVerificationConfirm:
    def test_confirm_success(self, client):
        user = UserFactory(is_email_verified=False, status="pending")
        issued = EmailVerificationService.issue(user=user)
        res = client.post(
            "/api/auth/email/verify/confirm/",
            {"token": issued["token"]},
            content_type="application/json",
        )
        assert res.status_code == 200
        user.refresh_from_db()
        assert user.is_email_verified is True

    def test_confirm_invalid(self, client):
        res = client.post(
            "/api/auth/email/verify/confirm/",
            {"token": "garbage"},
            content_type="application/json",
        )
        assert res.status_code == 400


class TestEmailVerificationResend:
    def test_resend_anti_enumeration(self, client):
        res = client.post(
            "/api/auth/email/verify/resend/",
            {"email": "ghost@test.local"},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["data"]["sent"] is True

    def test_resend_issues_new_token(self, client):
        user = UserFactory(is_email_verified=False)
        with patch("apps.accounts.tasks.email.verification.send_verification_email.apply"):
            res = client.post(
                "/api/auth/email/verify/resend/",
                {"email": user.email},
                content_type="application/json",
            )
        assert res.status_code == 200