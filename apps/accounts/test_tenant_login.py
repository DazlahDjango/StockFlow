from unittest.mock import patch

import pytest
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.constants import TokenScope, UserStatus
from apps.accounts.exceptions import InvalidCredentialsError, TokenRevokedError
from apps.accounts.models.session import Session
from apps.accounts.models.user import User
from apps.accounts.services.auth.authentication import AuthenticationService
from apps.accounts.services.auth.jwt import JWTService
from apps.tenants.models import TenantMembership


def _activate_user(user):
    user.status = UserStatus.ACTIVE
    user.is_active = True
    user.is_email_verified = True
    user.save(update_fields=["status", "is_active", "is_email_verified"])


@pytest.mark.django_db
def test_tenant_login_rejects_nonmember_before_creating_session(tenant, third_user):
    _activate_user(third_user)

    with patch(
        "apps.accounts.services.auth.authentication.authenticate",
        return_value=third_user,
    ) as authenticate:
        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login(
                email=third_user.email,
                password="test-pass-123",
                tenant=tenant,
            )

    authenticate.assert_called_once()
    assert not Session.objects.for_tenant(tenant).filter(user=third_user).exists()


@pytest.mark.django_db
def test_tenant_login_issues_tenant_scoped_tokens_for_active_member(tenant, owner_user):
    _activate_user(owner_user)

    with patch(
        "apps.accounts.services.auth.authentication.authenticate",
        return_value=owner_user,
    ):
        result = AuthenticationService.login(
            email=owner_user.email,
            password="test-pass-123",
            tenant=tenant,
        )

    access = AccessToken(result["tokens"]["access"])
    assert access["scope"] == TokenScope.TENANT
    assert access["tenant_id"] == str(tenant.id)
    assert result["session"].tenant_id == tenant.id


@pytest.mark.django_db
def test_tenant_login_endpoint_resolves_tenant_before_authentication(client, tenant, owner_user):
    _activate_user(owner_user)

    response = client.post(
        f"/api/t/{tenant.slug}/accounts/auth/login/",
        {"email": owner_user.email, "password": "test-pass-123"},
        content_type="application/json",
    )

    assert response.status_code == 200
    tokens = response.json()["data"]["tokens"]
    access = AccessToken(tokens["access"])
    assert access["tenant_id"] == str(tenant.id)


@pytest.mark.django_db
def test_platform_login_remains_tenantless(client):
    User.objects.create_platform_superadmin(
        email="platform@test.local",
        username="platform",
        password="test-pass-123",
    )

    response = client.post(
        "/api/auth/login/",
        {"email": "platform@test.local", "password": "test-pass-123"},
        content_type="application/json",
    )

    assert response.status_code == 200
    access = AccessToken(response.json()["data"]["tokens"]["access"])
    assert access["scope"] == TokenScope.PLATFORM
    assert "tenant_id" not in access


@pytest.mark.django_db
def test_mfa_completion_rechecks_membership_before_issuing_session(tenant, owner_user):
    _activate_user(owner_user)
    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    membership.soft_delete()

    with (
        patch(
            "apps.accounts.services.auth.authentication.JWTService.decode_mfa_token",
            return_value={
                "user_id": str(owner_user.id),
                "tenant_id": str(tenant.id),
                "scope": TokenScope.TENANT,
            },
        ),
        patch("apps.accounts.services.auth.authentication.MFAService.verify_code") as verify_code,
        pytest.raises(InvalidCredentialsError),
    ):
        AuthenticationService.verify_mfa(
            mfa_token="mfa-token",
            code="123456",
            tenant=tenant,
        )

    verify_code.assert_not_called()
    assert not Session.objects.for_tenant(tenant).filter(user=owner_user).exists()


@pytest.mark.django_db
def test_refresh_rejects_user_without_active_tenant_membership(tenant, owner_user):
    _activate_user(owner_user)
    session = Session.objects.create(
        tenant=tenant,
        user=owner_user,
        token_jti="pending-access",
        refresh_jti="pending-refresh",
        expires_at=timezone.now() + timezone.timedelta(days=1),
    )
    tokens = JWTService.issue_tokens(user=owner_user, tenant=tenant, session=session)
    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    membership.soft_delete()

    with pytest.raises(TokenRevokedError):
        JWTService.refresh_tokens(refresh_token=tokens["refresh"], tenant=tenant)
