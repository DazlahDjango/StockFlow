from apps.tenants.models import TenantMembership


def list_active_members(tenant):
    if tenant is None:
        return TenantMembership.objects.none()
    return TenantMembership.objects.for_tenant(tenant).active().with_user().order_by("user__email")


def list_all_members(tenant):
    if tenant is None:
        return TenantMembership.objects.none()
    return TenantMembership.objects.for_tenant(tenant).not_removed().with_user().order_by("user__email")


def membership_detail(tenant, membership_id):
    if tenant is None or membership_id is None:
        return None
    return TenantMembership.objects.for_tenant(tenant).with_user().filter(pk=membership_id).first()

def list_pending_invitations(tenant):
    from apps.tenants.models import TenantInvitation
    if tenant is None:
        return TenantInvitation.objects.none()
    return TenantInvitation.objects.for_tenant(tenant).pending().with_invited_by().order_by("-created_at")