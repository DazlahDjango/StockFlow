import pytest

from apps.accounts.models import User, UserProfile, Role, Permission, Session, MFADevice, APIKey


pytestmark = pytest.mark.django_db


def test_user_factory(user):
    assert user.pk is not None
    assert user.is_active is True
    assert user.is_email_verified is True
    assert user.status == "active"
    assert user.user_type == "tenant"


def test_user_factory_with_password():
    from apps.accounts.tests.factories import UserFactory
    user = UserFactory(password="StrongPass!123")
    assert user.check_password("StrongPass!123") is True
    assert user.password != "StrongPass!123"


def test_profile_factory():
    from apps.accounts.tests.factories import UserProfileFactory
    profile = UserProfileFactory()
    assert profile.pk is not None
    assert profile.user_id is not None
    assert profile.display_name != ""


def test_role_factory(tenant):
    from apps.accounts.tests.factories import RoleFactory
    role = RoleFactory(tenant=tenant)
    assert role.pk is not None
    assert role.tenant_id == tenant.pk
    assert role.is_system is False


def test_permission_factory(tenant):
    from apps.accounts.tests.factories import PermissionFactory
    perm = PermissionFactory(tenant=tenant)
    assert perm.pk is not None
    assert perm.tenant_id == tenant.pk
    assert perm.is_system is False


def test_session_factory(tenant, user):
    from apps.accounts.tests.factories import SessionFactory
    session = SessionFactory(tenant=tenant, user=user)
    assert session.pk is not None
    assert session.tenant_id == tenant.pk
    assert session.status == "active"
    assert session.is_active is True


def test_mfa_device_factory(tenant, user):
    from apps.accounts.tests.factories import MFADeviceFactory
    device = MFADeviceFactory(tenant=tenant, user=user)
    assert device.pk is not None
    assert device.mfa_type == "totp"
    assert device.is_active is True


def test_api_key_factory(tenant, user):
    from apps.accounts.tests.factories import APIKeyFactory
    key = APIKeyFactory(tenant=tenant, user=user)
    assert key.pk is not None
    assert key.tenant_id == tenant.pk
    assert key.status == "active"
    assert "read" in key.scopes


def test_email_verification_factory(user):
    from apps.accounts.tests.factories import EmailVerificationFactory
    ev = EmailVerificationFactory(user=user)
    assert ev.pk is not None
    assert ev.status == "pending"
    assert ev.is_usable is True


def test_password_reset_factory(user):
    from apps.accounts.tests.factories import PasswordResetFactory
    pr = PasswordResetFactory(user=user)
    assert pr.pk is not None
    assert pr.status == "pending"
    assert pr.is_usable is True


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk

    users_a = set(User.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    users_b = set(User.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert users_a == {tenant_a.owner_id}
    assert users_b == {tenant_b.owner_id}
    assert users_a.isdisjoint(users_b)
    assert set(User.objects.for_tenant_id(tenant_a.pk).values_list("pk", flat=True)) == users_a
    assert list(User.objects.for_tenant(tenant_a).with_memberships()) == [
        tenant_a.owner
    ]

    from apps.accounts.tests.factories import PermissionFactory, RoleFactory

    role_b = RoleFactory(tenant=tenant_b)
    permission_b = PermissionFactory(tenant=tenant_b)
    assert Role.objects.for_tenant(tenant_a).count() == 0
    assert Role.objects.for_tenant(tenant_b).filter(pk=role_b.pk).exists()
    assert Permission.objects.custom_for_tenant(tenant_a).count() == 0
    assert Permission.objects.custom_for_tenant(tenant_b).filter(pk=permission_b.pk).exists()