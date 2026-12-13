import pytest
from apps.common.constants import AuditAction 
from apps.accounts.models import Session
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory
from apps.common.models import AuditEvent

pytestmark = pytest.mark.django_db


class TestAccountAudit:
    def test_login_succeeded_creates_event(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        AccountAuditService.login_succeeded(actor=user, tenant=tenant, session=session)
        event = AuditEvent.objects.filter(action="login_success", tenant=tenant).first()
        assert event is not None
        assert event.actor_id == user.id

    def test_login_failed_creates_security_event(self, tenant):
        AccountAuditService.login_failed(email="x@x.com", reason="bad_password", tenant=tenant)
        event = AuditEvent.objects.filter(action="login_failed", tenant=tenant).first()
        assert event is not None
        assert event.metadata["reason"] == "bad_password"

    def test_password_changed_event(self):
        user = UserFactory()
        AccountAuditService.password_changed(actor=user, user=user)
        event = AuditEvent.objects.filter(action="password_changed").first()
        assert event is not None
        assert event.actor_id == user.id

    def test_mfa_enabled_event(self, tenant):
        user = UserFactory()
        from apps.accounts.tests.factories import MFADeviceFactory
        device = MFADeviceFactory(tenant=tenant, user=user)
        AccountAuditService.mfa_enabled(actor=user, tenant=tenant, device=device)
        event = AuditEvent.objects.filter(action="mfa_enabled", tenant=tenant).first()
        assert event is not None