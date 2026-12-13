import pytest
from apps.accounts.models import Session, APIKey, MFADevice, Role, Permission
from apps.accounts.services.auth.api_key import APIKeyService
from apps.accounts.services.auth.mfa import MFAService
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory, RoleFactory

pytestmark = pytest.mark.django_db


class TestTenantIsolation:
    def test_sessions_isolated_by_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user_a = UserFactory()
        user_b = UserFactory()

        session_a = SessionService.create_session(user=user_a, tenant=tenant_a)
        session_b = SessionService.create_session(user=user_b, tenant=tenant_b)

        assert Session.objects.for_tenant(tenant_a).filter(pk=session_a.pk).exists()
        assert not Session.objects.for_tenant(tenant_a).filter(pk=session_b.pk).exists()

    def test_api_keys_isolated_by_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user_a = UserFactory()
        user_b = UserFactory()

        key_a = APIKeyService.create_key(user=user_a, tenant=tenant_a, name="A")
        key_b = APIKeyService.create_key(user=user_b, tenant=tenant_b, name="B")

        with pytest.raises(Exception):
            APIKeyService.authenticate(raw_key=key_a["api_key"], tenant=tenant_b)

    def test_mfa_devices_isolated_by_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()

        enroll = MFAService.enroll_totp(user=user, tenant=tenant_a)

        # Same user in tenant_b cannot see the device
        assert not MFADevice.objects.for_tenant(tenant_b).filter(pk=enroll["device_id"]).exists()

    def test_roles_isolated_by_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        role_a = RoleFactory(tenant=tenant_a, code="admin", name="Admin")
        role_b = RoleFactory(tenant=tenant_b, code="admin", name="Admin")

        assert Role.objects.for_tenant(tenant_a).filter(pk=role_a.pk).exists()
        assert not Role.objects.for_tenant(tenant_a).filter(pk=role_b.pk).exists()


class TestCrossTenantPermission:
    def test_permission_lookup_scoped_to_tenant(self, two_tenants):
        from apps.accounts.tests.factories import PermissionFactory
        tenant_a, tenant_b = two_tenants
        perm_a = PermissionFactory(tenant=tenant_a, code="user.read")
        perm_b = PermissionFactory(tenant=tenant_b, code="inventory.read")

        assert Permission.objects.for_tenant(tenant_a).filter(code="user.read").exists()
        assert not Permission.objects.for_tenant(tenant_a).filter(code="inventory.read").exists()