# apps/reporting/services/data/tenants.py
from datetime import timedelta

from django.db.models import Count, Q, F
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_tenant",
    "get_tenants_by_status",
    "get_tenants_by_country",
    "get_tenants_by_currency",
    "get_tenants_summary",
    "get_tenant_lifecycle_summary",
    "get_memberships",
    "get_memberships_by_role",
    "get_memberships_by_status",
    "get_active_memberships",
    "get_suspended_memberships",
    "get_owner_memberships",
    "get_recent_memberships",
    "get_memberships_summary",
    "get_invitations",
    "get_invitations_by_status",
    "get_pending_invitations",
    "get_expired_invitations",
    "get_expiring_invitations",
    "get_invitation_acceptance_rate",
    "get_invitations_summary",
    "get_domains",
    "get_domains_by_status",
    "get_verified_domains",
    "get_primary_domain",
    "get_domain_verification_rate",
    "get_domains_summary",
    "get_tenant_settings",
    "get_settings_currency_breakdown",
    "get_settings_timezone_breakdown",
    "get_settings_inventory_policy_breakdown",
    "get_settings_summary",
    "get_quotas",
    "get_quota_utilization",
    "get_quotas_at_capacity",
    "get_quotas_summary",
    "get_tenant_audit_events",
    "get_tenant_audit_summary",
    "get_tenant_activity_feed",
]


def _membership_qs(scope):
    from apps.tenants.models import TenantMembership
    tenant = tenant_or_none(scope)
    if tenant is None:
        return TenantMembership.objects.none()
    return TenantMembership.objects.for_tenant(tenant)


def _invitation_qs(scope):
    from apps.tenants.models import TenantInvitation
    tenant = tenant_or_none(scope)
    if tenant is None:
        return TenantInvitation.objects.none()
    return TenantInvitation.objects.for_tenant(tenant)


def _domain_qs(scope):
    from apps.tenants.models import TenantDomain
    tenant = tenant_or_none(scope)
    if tenant is None:
        return TenantDomain.objects.none()
    return TenantDomain.objects.for_tenant(tenant)


def _quota_qs(scope):
    from apps.tenants.models import TenantQuota
    tenant = tenant_or_none(scope)
    if tenant is None:
        return TenantQuota.objects.none()
    return TenantQuota.objects.for_tenant(tenant)


def _audit_qs(scope):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    return AuditEvent.objects.filter(tenant=tenant)


def _tenant_audit_target_types():
    return (
        "tenants.tenant",
        "tenants.tenantmembership",
        "tenants.tenantinvitation",
        "tenants.tenantdomain",
        "tenants.tenantsettings",
        "tenants.tenantquota",
    )


def get_tenant(scope):
    from apps.tenants.models import Tenant
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Tenant.objects.none()
    return Tenant.objects.all_tenants().filter(pk=tenant.pk)


def get_tenants_by_status(scope):
    from apps.tenants.models import Tenant
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    qs = Tenant.objects.all_tenants().filter(pk=tenant.pk)
    return list(qs.values("status").annotate(count=Count("id")).order_by("status"))


def get_tenants_by_country(scope):
    from apps.tenants.models import Tenant
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    qs = Tenant.objects.all_tenants().filter(pk=tenant.pk)
    return list(qs.values("country").annotate(count=Count("id")).order_by("country"))


def get_tenants_by_currency(scope):
    from apps.tenants.models import Tenant
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    qs = Tenant.objects.all_tenants().filter(pk=tenant.pk)
    return list(qs.values("currency").annotate(count=Count("id")).order_by("currency"))


def get_tenants_summary(scope):
    from apps.tenants.models import Tenant
    from apps.tenants.constants import TenantStatus
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {"total": 0, "active": 0, "suspended": 0, "archived": 0, "deleted": 0}
    qs = Tenant.objects.all_tenants().filter(pk=tenant.pk)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status=TenantStatus.ACTIVE)),
        suspended=Count("id", filter=Q(status=TenantStatus.SUSPENDED)),
        archived=Count("id", filter=Q(status=TenantStatus.ARCHIVED)),
        deleted=Count("id", filter=Q(is_deleted=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_tenant_lifecycle_summary(scope):
    from apps.tenants.models import Tenant
    tenant = tenant_or_none(scope)
    empty = {"created_at": None, "suspended_at": None, "archived_at": None, "activated": False, "suspended": False, "archived": False}
    if tenant is None:
        return empty
    obj = Tenant.objects.all_tenants().filter(pk=tenant.pk).first()
    if obj is None:
        return empty
    return {
        "created_at": obj.created_at.isoformat() if obj.created_at else None,
        "suspended_at": obj.suspended_at.isoformat() if obj.suspended_at else None,
        "archived_at": obj.archived_at.isoformat() if obj.archived_at else None,
        "activated": obj.is_active,
        "suspended": obj.is_suspended,
        "archived": obj.is_archived,
    }


def get_memberships(scope, *, role=None, status=None, since=None):
    qs = _membership_qs(scope)
    if role: qs = qs.filter(role=role)
    if status: qs = qs.filter(status=status)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("user__email", "id")


def get_memberships_by_role(scope):
    return list(_membership_qs(scope).active().values("role").annotate(count=Count("id")).order_by("role"))


def get_memberships_by_status(scope):
    return list(_membership_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_active_memberships(scope):
    return _membership_qs(scope).active().with_user().order_by("user__email", "id")


def get_suspended_memberships(scope):
    return _membership_qs(scope).suspended().with_user().order_by("-suspended_at")


def get_owner_memberships(scope):
    return _membership_qs(scope).owners().with_user().order_by("user__email")


def get_recent_memberships(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _membership_qs(scope).filter(accepted_at__isnull=False, accepted_at__gte=start, accepted_at__lte=end).with_user().order_by("-accepted_at")


def get_memberships_summary(scope):
    from apps.tenants.constants import MembershipStatus
    start, end = date_bounds(scope, days=30)
    qs = _membership_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status=MembershipStatus.ACTIVE, is_active=True)),
        invited=Count("id", filter=Q(status=MembershipStatus.INVITED)),
        suspended=Count("id", filter=Q(status=MembershipStatus.SUSPENDED)),
        removed=Count("id", filter=Q(status=MembershipStatus.REMOVED)),
        owners=Count("id", filter=Q(role="business_owner", status=MembershipStatus.ACTIVE, is_active=True)),
        admins=Count("id", filter=Q(role__in=("system_admin", "business_owner"), status=MembershipStatus.ACTIVE, is_active=True)),
        new_last_period=Count("id", filter=Q(accepted_at__gte=start, accepted_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_invitations(scope, *, status=None, since=None):
    qs = _invitation_qs(scope)
    if status: qs = qs.filter(status=status)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "id")


def get_invitations_by_status(scope):
    return list(_invitation_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_pending_invitations(scope):
    return _invitation_qs(scope).pending().order_by("expires_at")


def get_expired_invitations(scope):
    from apps.tenants.constants import InvitationStatus
    return _invitation_qs(scope).filter(status=InvitationStatus.EXPIRED).order_by("-expires_at")


def get_expiring_invitations(scope, *, days=3):
    from apps.tenants.constants import InvitationStatus
    now = timezone.now()
    cutoff = now + timedelta(days=days)
    return _invitation_qs(scope).filter(status=InvitationStatus.PENDING, expires_at__gte=now, expires_at__lte=cutoff).order_by("expires_at")


def get_invitation_acceptance_rate(scope, *, days=90):
    from apps.tenants.constants import InvitationStatus
    start, end = date_bounds(scope, days=days)
    qs = _invitation_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(issued=Count("id"), accepted=Count("id", filter=Q(status=InvitationStatus.ACCEPTED)))
    issued = agg["issued"] or 0
    accepted = agg["accepted"] or 0
    return {
        "issued": issued,
        "accepted": accepted,
        "acceptance_rate_pct": round((accepted / issued) * 100, 2) if issued else 0.0,
    }


def get_invitations_summary(scope):
    from apps.tenants.constants import InvitationStatus
    qs = _invitation_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status=InvitationStatus.PENDING)),
        accepted=Count("id", filter=Q(status=InvitationStatus.ACCEPTED)),
        declined=Count("id", filter=Q(status=InvitationStatus.DECLINED)),
        revoked=Count("id", filter=Q(status=InvitationStatus.REVOKED)),
        expired=Count("id", filter=Q(status=InvitationStatus.EXPIRED)),
    )
    return {**{k: (v or 0) for k, v in agg.items()}, **get_invitation_acceptance_rate(scope)}


def get_domains(scope, *, status=None, is_primary=None):
    qs = _domain_qs(scope)
    if status: qs = qs.filter(status=status)
    if is_primary is not None: qs = qs.filter(is_primary=is_primary)
    return qs.order_by("-is_primary", "hostname", "id")


def get_domains_by_status(scope):
    return list(_domain_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_verified_domains(scope):
    from apps.tenants.constants import DomainStatus
    return _domain_qs(scope).filter(status=DomainStatus.VERIFIED).order_by("-verified_at")


def get_primary_domain(scope):
    return _domain_qs(scope).filter(is_primary=True).order_by("hostname")


def get_domain_verification_rate(scope):
    from apps.tenants.constants import DomainStatus
    qs = _domain_qs(scope)
    agg = qs.aggregate(total=Count("id"), verified=Count("id", filter=Q(status=DomainStatus.VERIFIED)))
    total = agg["total"] or 0
    verified = agg["verified"] or 0
    return {
        "total": total,
        "verified": verified,
        "verification_rate_pct": round((verified / total) * 100, 2) if total else 0.0,
    }


def get_domains_summary(scope):
    from apps.tenants.constants import DomainStatus
    qs = _domain_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status=DomainStatus.PENDING)),
        verified=Count("id", filter=Q(status=DomainStatus.VERIFIED)),
        failed=Count("id", filter=Q(status=DomainStatus.FAILED)),
        primary=Count("id", filter=Q(is_primary=True)),
    )
    return {**{k: (v or 0) for k, v in agg.items()}, **get_domain_verification_rate(scope)}


def get_tenant_settings(scope):
    from apps.tenants.models import TenantSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return TenantSettings.objects.none()
    return TenantSettings.objects.for_tenant(tenant)


def get_settings_currency_breakdown(scope):
    from apps.tenants.models import TenantSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    return list(TenantSettings.objects.for_tenant(tenant).values("currency").annotate(count=Count("id")).order_by("currency"))


def get_settings_timezone_breakdown(scope):
    from apps.tenants.models import TenantSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    return list(TenantSettings.objects.for_tenant(tenant).values("timezone").annotate(count=Count("id")).order_by("timezone"))


def _yes_no(qs, field):
    return {"enabled": qs.filter(**{field: True}).count(), "disabled": qs.filter(**{field: False}).count()}


def get_settings_inventory_policy_breakdown(scope):
    from apps.tenants.models import TenantSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {
            "allow_negative_stock": {"enabled": 0, "disabled": 0},
            "require_po_approval": {"enabled": 0, "disabled": 0},
            "require_stock_adjustment_reason": {"enabled": 0, "disabled": 0},
        }
    qs = TenantSettings.objects.for_tenant(tenant)
    return {
        "allow_negative_stock": _yes_no(qs, "allow_negative_stock"),
        "require_po_approval": _yes_no(qs, "require_po_approval"),
        "require_stock_adjustment_reason": _yes_no(qs, "require_stock_adjustment_reason"),
    }


def get_settings_summary(scope):
    from apps.tenants.models import TenantSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {"total": 0, "with_po_approval": 0, "allowing_negative_stock": 0, "with_default_warehouse": 0, "with_po_threshold": 0}
    qs = TenantSettings.objects.for_tenant(tenant)
    return {
        "total": qs.count(),
        "with_po_approval": qs.filter(require_po_approval=True).count(),
        "allowing_negative_stock": qs.filter(allow_negative_stock=True).count(),
        "with_default_warehouse": qs.exclude(default_warehouse_code="").count(),
        "with_po_threshold": qs.filter(po_approval_threshold__isnull=False).count(),
    }


def get_quotas(scope, *, key=None):
    qs = _quota_qs(scope)
    if key: qs = qs.filter(key=key)
    return qs.order_by("key", "id")


def get_quota_utilization(scope):
    results = []
    for quota in _quota_qs(scope):
        pct = round((quota.used / quota.limit) * 100, 2) if quota.limit else 0.0
        results.append({
            "key": quota.key,
            "used": quota.used,
            "limit": quota.limit,
            "remaining": max(quota.limit - quota.used, 0),
            "utilization_pct": pct,
        })
    return results


def get_quotas_at_capacity(scope):
    from django.db.models import F
    return _quota_qs(scope).filter(used__gte=F("limit"))


def get_quotas_summary(scope):
    qs = _quota_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        at_capacity=Count("id", filter=Q(limit__gt=0, used__gte=F("limit"))),
        near_capacity=Count("id", filter=Q(limit__gt=0, used__gte=F("limit") * 0.8, used__lt=F("limit"))),
        unlimited=Count("id", filter=Q(limit=0)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_tenant_audit_events(scope, *, action=None, actor_id=None, since=None):
    qs = _audit_qs(scope).filter(target_type__in=_tenant_audit_target_types())
    if action: qs = qs.filter(action=action)
    if actor_id: qs = qs.filter(actor_id=actor_id)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "-id")


def get_tenant_audit_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _audit_qs(scope).filter(target_type__in=_tenant_audit_target_types(), created_at__gte=start, created_at__lte=end)
    return {
        "total": qs.count(),
        "top_actions": list(qs.values("action").annotate(count=Count("id")).order_by("-count")[:20]),
        "top_target_types": list(qs.values("target_type").annotate(count=Count("id")).order_by("-count")[:10]),
    }


def get_tenant_activity_feed(scope, *, days=30, limit=50):
    start, end = date_bounds(scope, days=days)
    return list(_audit_qs(scope).filter(target_type__in=_tenant_audit_target_types(), created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])