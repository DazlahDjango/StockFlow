import pytest
from unittest.mock import patch

from apps.accounts.services.registration.invitation import InvitationService
from apps.accounts.tests.factories import RoleFactory, UserFactory

pytestmark = pytest.mark.django_db


class TestInvitationSend:
    def test_admin_can_send(self, authenticated_tenant_client, tenant):
        role = RoleFactory(tenant=tenant, code="viewer", name="Viewer")
        with patch("apps.accounts.tasks.email.invitations.send_invitation_email.apply"):
            res = authenticated_tenant_client.post(
                f"/api/t/{tenant.slug}/accounts/invitations/send/",
                {"email": "invitee@test.local", "role_id": str(role.id)},
                content_type="application/json",
            )
        assert res.status_code == 201
        assert res.json()["data"]["email"] == "invitee@test.local"

    def test_non_admin_cannot_send(self, client, tenant):
        from apps.accounts.constants import UserStatus
        from apps.tenants.models import TenantMembership
        member = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        member.set_password("StrongPass!123")
        member.save()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=member,
            role="member",
            status="active",
            is_active=True,
        )
        login = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": member.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        token = login.json()["data"]["tokens"]["access"]
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/invitations/send/",
            {"email": "invitee@test.local"},
            content_type="application/json",
        )
        assert res.status_code == 403


class TestInvitationAccept:
    def test_accept_valid_token(self, client, tenant):
        invitee = UserFactory(email="invitee@test.local")
        RoleFactory(
            tenant=tenant,
            code="member_default",
            name="Member",
            is_default=True,
        )
        issued = InvitationService.issue(tenant=tenant, email=invitee.email)
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/invitations/accept/",
            {"token": issued["token"], "email": invitee.email},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["data"]["accepted"] is True

    def test_accept_invalid_token(self, client, tenant):
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/invitations/accept/",
            {"token": "garbage", "email": "x@x.com"},
            content_type="application/json",
        )
        assert res.status_code == 404


class TestInvitationRevoke:
    def test_revoke_valid(self, authenticated_tenant_client, tenant):
        RoleFactory(
            tenant=tenant,
            code="member_default",
            name="Member",
            is_default=True,
        )
        issued = InvitationService.issue(tenant=tenant, email="invitee@test.local")
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/invitations/{issued['invitation'].id}/revoke/",
        )
        assert res.status_code == 200

    def test_revoke_404_unknown(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/invitations/999999/revoke/",
        )
        assert res.status_code == 404