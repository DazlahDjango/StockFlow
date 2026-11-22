from django.db.models import Count, Q

from apps.tenants.constants import InvitationStatus, MembershipStatus
from apps.tenants.models import TenantInvitation, TenantMembership


def analytics_for_tenant(tenant):
    if tenant is None:
        return {}
    role_breakdown = dict(
        TenantMembership.objects.for_tenant(tenant).active().values_list("role").annotate(count=Count("id"))
    )
    member_status_breakdown = dict(
        TenantMembership.objects.for_tenant(tenant).values_list("status").annotate(count=Count("id"))
    )
    invitation_status_breakdown = dict(
        TenantInvitation.objects.for_tenant(tenant).values_list("status").annotate(count=Count("id"))
    )
    return {
        "members_by_role": role_breakdown,
        "members_by_status": member_status_breakdown,
        "invitations_by_status": invitation_status_breakdown,
        "active_members": TenantMembership.objects.for_tenant(tenant).filter(status=MembershipStatus.ACTIVE, is_active=True).count(),
        "pending_invitations": TenantInvitation.objects.for_tenant(tenant).filter(status=InvitationStatus.PENDING).count(),
    }