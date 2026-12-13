import pytest
from unittest.mock import patch

from apps.accounts.services.registration.email_verification import EmailVerificationService
from apps.accounts.services.auth import PasswordService
from apps.accounts.services.registration.invitation import InvitationService
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.tasks.email.verification import send_verification_email
from apps.accounts.tasks.email.password_reset import send_password_reset_email
from apps.accounts.tasks.email.security_alerts import send_security_alert_email
from apps.accounts.tasks.email.invitations import send_invitation_email
from apps.accounts.tests.factories import RoleFactory, UserFactory
from apps.common.constants import UserRole

pytestmark = pytest.mark.django_db


class TestVerificationEmailTask:
    def test_send_verification_email_calls_backend(self):
        user = UserFactory(is_email_verified=False)
        result = EmailVerificationService.issue(user=user)

        with patch("apps.accounts.tasks.email.verification.send_email") as mock_send:
            send_verification_email.apply(kwargs={
                "user_id": user.id,
                "verification_id": result["verification_id"],
                "raw_token": result["token"],
                "tenant_id": None,
            })
            mock_send.assert_called_once()
            kwargs = mock_send.call_args.kwargs
            assert kwargs["to"] == user.email
            assert result["token"] in kwargs["text_body"]


class TestPasswordResetEmailTask:
    def test_send_password_reset_email_calls_backend(self):
        user = UserFactory()
        result = PasswordService.request_reset(email=user.email)

        with patch("apps.accounts.tasks.email.password_reset.send_email") as mock_send:
            send_password_reset_email.apply(kwargs={
                "user_id": user.id,
                "reset_id": result["reset_id"],
                "raw_token": result["token"],
                "tenant_id": None,
            })
            mock_send.assert_called_once()
            assert result["token"] in mock_send.call_args.kwargs["text_body"]


class TestSecurityAlertTask:
    def test_send_security_alert_records_correct_subject(self):
        user = UserFactory()
        with patch("apps.accounts.tasks.email.security_alerts.send_email") as mock_send:
            send_security_alert_email.apply(kwargs={
                "user_id": user.id,
                "event": "password_changed",
                "metadata": {"ip": "10.0.0.1"},
                "tenant_id": None,
            })
            mock_send.assert_called_once()
            assert "password" in mock_send.call_args.kwargs["subject"].lower()


class TestInvitationEmailTask:
    def test_send_invitation_email_includes_accept_url(self, tenant):
        RoleFactory(tenant=tenant, code=UserRole.WAREHOUSE_STAFF, is_default=True)
        result = InvitationService.issue(tenant=tenant, email="invitee@test.local", invited_by=None)

        with patch("apps.accounts.tasks.email.invitations.send_email") as mock_send:
            send_invitation_email.apply(kwargs={
                "email": "invitee@test.local",
                "token": result["token"],
                "tenant_id": tenant.id,
                "invited_by_id": None,
                "expires_at": result["invitation"].expires_at.isoformat(),
            })
            mock_send.assert_called_once()
            assert result["token"] in mock_send.call_args.kwargs["text_body"]
            assert tenant.name in mock_send.call_args.kwargs["text_body"]