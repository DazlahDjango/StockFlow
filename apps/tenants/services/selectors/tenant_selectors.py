from django.db.models import Count, Q

from apps.tenants.models import Tenant


def list_tenants_for_user(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return Tenant.objects.none()
    return Tenant.objects.for_user(user).not_archived().select_related("owner").order_by("name")


def tenant_detail(tenant):
    if tenant is None:
        return None
    return Tenant.objects.with_member_counts().select_related("owner").filter(pk=tenant.pk).first()


def tenant_summary(tenant):
    if tenant is None:
        return None
    stats = Tenant.objects.filter(pk=tenant.pk).aggregate(
        member_count=Count("memberships", filter=Q(memberships__is_active=True, memberships__status="active")),
        domain_count=Count("domains", distinct=True),
        invitation_count=Count("invitations", filter=Q(invitations__status="pending"), distinct=True),
    )
    return {
        "id": tenant.pk,
        "slug": tenant.slug,
        "name": tenant.name,
        "status": tenant.status,
        **stats,
    }