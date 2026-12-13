import pytest
from django.utils import timezone

from apps.accounts.services.registration.invitation import InvitationService
from apps.accounts.tests.factories import UserFactory, RoleFactory
from apps.common.constants import UserRole
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


class TestInvitationEndToEnd:
    def test_issue_accept_and_membership(self, tenant):
        role = RoleFactory(tenant=tenant, code="viewer", name="Viewer")
        invitee = UserFactory(email="invitee@test.local")
        inviter = UserFactory()

        # 1. Issue invitation
        issued = InvitationService.issue(
            tenant=tenant,
            email=invitee.email,
            role_id=str(role.id),
            invited_by=inviter,
        )
        assert issued["token"]
        assert issued["invitation"].role == "viewer"

        # 2. Accept
        accepted = InvitationService.accept(
            token=issued["token"], email=invitee.email, tenant=tenant,
        )
        InvitationService.mark_accepted(invitation=accepted["invitation"], user=invitee)

        # 3. Membership created
        membership = TenantMembership.objects.resolve_for(invitee, tenant)
        assert membership is not None
        assert membership.role == "viewer"

    def test_expired_invitation_marks_expired_and_raises(self, tenant):
        from apps.accounts.exceptions import InvitationExpiredError

        RoleFactory(tenant=tenant, code=UserRole.WAREHOUSE_STAFF, is_default=True)
        issued = InvitationService.issue(tenant=tenant, email="x@x.com")
        issued["invitation"].expires_at = timezone.now() - timezone.timedelta(hours=1)
        issued["invitation"].save()

        with pytest.raises(InvitationExpiredError):
            InvitationService.accept(token=issued["token"], email="x@x.com", tenant=tenant)

        issued["invitation"].refresh_from_db()
        assert issued["invitation"].status == "expired"