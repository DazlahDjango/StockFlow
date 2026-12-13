import pytest
from django.utils import timezone

from apps.accounts.exceptions import (
    InvitationAlreadyAcceptedError,
    InvitationAlreadyRevokedError,
    InvitationEmailMismatchError,
    InvitationExpiredError,
    InvitationNotFoundError,
    TenantContextMissingError,
)
from apps.accounts.api.serializers.invitation import InvitationSerializer
from apps.accounts.services.registration.invitation import InvitationService
from apps.accounts.tests.factories import RoleFactory, UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import InvitationStatus, MembershipStatus
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


def issue_invitation(*, tenant, email="invitee@test.local"):
    RoleFactory(
        tenant=tenant,
        code=UserRole.WAREHOUSE_STAFF,
        is_default=True,
    )
    return InvitationService.issue(tenant=tenant, email=email)


class TestIssue:
    def test_issue_creates_invitation(self, tenant):
        result = issue_invitation(tenant=tenant)
        assert result["token"]
        assert result["invitation"].email == "invitee@test.local"
        assert result["invitation"].role == UserRole.WAREHOUSE_STAFF

    def test_serializer_reports_integer_model_id_and_selected_role_id(self, tenant):
        role = RoleFactory(
            tenant=tenant,
            code=UserRole.WAREHOUSE_STAFF,
            is_default=True,
        )
        result = InvitationService.issue(
            tenant=tenant,
            email="invitee@test.local",
            role_id=role.pk,
        )

        data = InvitationSerializer(result["invitation"]).data
        assert data["id"] == str(result["invitation"].pk)
        assert str(data["role_id"]) == str(role.pk)

    def test_issue_without_tenant_raises(self):
        with pytest.raises(TenantContextMissingError):
            InvitationService.issue(tenant=None, email="x@x.com")


class TestAccept:
    def test_accept_with_valid_token(self, tenant):
        result = issue_invitation(tenant=tenant)
        accept = InvitationService.accept(token=result["token"], email="invitee@test.local", tenant=tenant)
        assert accept["invitation"].id == result["invitation"].id
        user = UserFactory(email="invitee@test.local")
        invitation = InvitationService.mark_accepted(invitation=accept["invitation"], user=user)
        assert invitation.status == InvitationStatus.ACCEPTED
        assert invitation.accepted_by_id == user.pk
        assert TenantMembership.objects.resolve_for(user, tenant).status == MembershipStatus.ACTIVE

    def test_accept_with_wrong_email_raises(self, tenant):
        result = issue_invitation(tenant=tenant)
        with pytest.raises(InvitationEmailMismatchError):
            InvitationService.accept(token=result["token"], email="other@test.local", tenant=tenant)

    def test_accept_expired_raises(self, tenant):
        result = issue_invitation(tenant=tenant)
        result["invitation"].expires_at = timezone.now() - timezone.timedelta(hours=1)
        result["invitation"].save()
        with pytest.raises(InvitationExpiredError):
            InvitationService.accept(token=result["token"], email="invitee@test.local", tenant=tenant)
        result["invitation"].refresh_from_db()
        assert result["invitation"].status == InvitationStatus.EXPIRED

    def test_accept_unknown_raises(self, tenant):
        with pytest.raises(InvitationNotFoundError):
            InvitationService.accept(token="garbage", email="x@x.com", tenant=tenant)


class TestRevoke:
    def test_revoke_marks_revoked(self, tenant):
        result = issue_invitation(tenant=tenant)
        InvitationService.revoke(tenant=tenant, invitation_id=result["invitation"].id)
        result["invitation"].refresh_from_db()
        assert result["invitation"].status == InvitationStatus.REVOKED

    def test_revoke_unknown_raises(self, tenant):
        with pytest.raises(InvitationNotFoundError):
            InvitationService.revoke(tenant=tenant, invitation_id="00000000-0000-0000-0000-000000000000")