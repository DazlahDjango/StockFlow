# apps/reporting/services/data/suppliers.py
from datetime import timedelta

from django.db.models import Count, F, Q, Sum
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_suppliers",
    "get_suppliers_by_status",
    "get_suppliers_by_type",
    "get_suppliers_by_risk_level",
    "get_suppliers_by_country",
    "get_suppliers_by_currency",
    "get_suppliers_by_payment_term",
    "get_preferred_suppliers",
    "get_blocked_suppliers",
    "get_archived_suppliers",
    "get_purchasable_suppliers",
    "get_recently_created_suppliers",
    "get_recently_updated_suppliers",
    "get_suppliers_without_contacts",
    "get_suppliers_without_addresses",
    "get_suppliers_without_bank_accounts",
    "get_suppliers_with_unverified_bank_accounts",
    "get_suppliers_with_expiring_documents",
    "get_suppliers_with_expired_documents",
    "get_suppliers_with_pending_documents",
    "get_suppliers_by_category",
    "get_suppliers_by_tag",
    "get_suppliers_by_capability",
    "get_suppliers_summary",
    "get_contacts",
    "get_primary_contacts",
    "get_contacts_by_role",
    "get_suppliers_without_primary_contact",
    "get_contacts_summary",
    "get_addresses",
    "get_addresses_by_type",
    "get_default_addresses",
    "get_addresses_by_country",
    "get_suppliers_without_default_billing_address",
    "get_addresses_summary",
    "get_documents",
    "get_documents_by_status",
    "get_documents_by_type",
    "get_pending_documents",
    "get_approved_documents",
    "get_rejected_documents",
    "get_expired_documents",
    "get_expiring_soon_documents",
    "get_documents_summary",
    "get_suppliers_missing_required_documents",
    "get_categories",
    "get_active_categories",
    "get_categories_with_supplier_counts",
    "get_categories_summary",
    "get_bank_accounts",
    "get_bank_accounts_by_type",
    "get_bank_accounts_by_currency",
    "get_verified_bank_accounts",
    "get_unverified_bank_accounts",
    "get_primary_bank_accounts",
    "get_bank_accounts_summary",
    "get_notes",
    "get_pinned_notes",
    "get_notes_by_visibility",
    "get_notes_summary",
    "get_settings",
    "get_disabled_settings",
    "get_settings_summary",
    "get_quotas",
    "get_exceeded_quotas",
    "get_near_capacity_quotas",
    "get_quotas_summary",
    "get_audit_events",
    "get_activity_feed",
    "get_security_audit_events",
    "get_audit_summary",
    "get_lifecycle_events",
    "get_suppliers_activated_recently",
    "get_suppliers_blocked_recently",
    "get_suppliers_archived_recently",
    "get_suppliers_restored_recently",
]


def _supplier_qs(scope):
    from apps.suppliers.models import Supplier
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Supplier.objects.none()
    return Supplier.objects.for_tenant(tenant).active()


def _contact_qs(scope):
    from apps.suppliers.models import SupplierContact
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierContact.objects.none()
    return SupplierContact.objects.for_tenant(tenant).active()


def _address_qs(scope):
    from apps.suppliers.models import SupplierAddress
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierAddress.objects.none()
    return SupplierAddress.objects.for_tenant(tenant).active()


def _document_qs(scope):
    from apps.suppliers.models import SupplierDocument
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierDocument.objects.none()
    return SupplierDocument.objects.for_tenant(tenant).active()


def _category_qs(scope):
    from apps.suppliers.models import SupplierCategory
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierCategory.objects.none()
    return SupplierCategory.objects.for_tenant(tenant).active()


def _bank_account_qs(scope):
    from apps.suppliers.models import SupplierBankAccount
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierBankAccount.objects.none()
    return SupplierBankAccount.objects.for_tenant(tenant).active()


def _note_qs(scope):
    from apps.suppliers.models import SupplierNote
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierNote.objects.none()
    return SupplierNote.objects.for_tenant(tenant).active()


def _setting_qs(scope):
    from apps.suppliers.models import SupplierSetting
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierSetting.objects.none()
    return SupplierSetting.objects.for_tenant(tenant).active()


def _quota_qs(scope):
    from apps.suppliers.models import SupplierQuota
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierQuota.objects.none()
    return SupplierQuota.objects.for_tenant(tenant).active()


def _audit_qs(scope):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    return AuditEvent.objects.filter(tenant=tenant, target_type__startswith="supplier.")


def get_suppliers(scope, *, status=None, supplier_type=None, risk_level=None):
    qs = _supplier_qs(scope)
    if status: qs = qs.filter(status=status)
    if supplier_type: qs = qs.filter(type=supplier_type)
    if risk_level: qs = qs.filter(risk_level=risk_level)
    return qs.order_by("name", "id")


def get_suppliers_by_status(scope):
    return list(_supplier_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_suppliers_by_type(scope):
    return list(_supplier_qs(scope).values("type").annotate(count=Count("id")).order_by("type"))


def get_suppliers_by_risk_level(scope):
    return list(_supplier_qs(scope).values("risk_level").annotate(count=Count("id")).order_by("risk_level"))


def get_suppliers_by_country(scope):
    return list(_supplier_qs(scope).values("country").annotate(count=Count("id")).order_by("-count"))


def get_suppliers_by_currency(scope):
    return list(_supplier_qs(scope).values("currency").annotate(count=Count("id")).order_by("-count"))


def get_suppliers_by_payment_term(scope):
    return list(_supplier_qs(scope).values("payment_term").annotate(count=Count("id")).order_by("payment_term"))


def get_preferred_suppliers(scope):
    return _supplier_qs(scope).filter(is_preferred=True).order_by("name", "id")


def get_blocked_suppliers(scope):
    from apps.suppliers.constants import SupplierStatus
    return _supplier_qs(scope).filter(Q(status=SupplierStatus.BLOCKED) | Q(is_blocked_for_procurement=True)).order_by("-blocked_at", "id")


def get_archived_suppliers(scope):
    from apps.suppliers.constants import SupplierStatus
    return _supplier_qs(scope).filter(status=SupplierStatus.ARCHIVED).order_by("-archived_at", "id")


def get_purchasable_suppliers(scope):
    from apps.suppliers.constants import SupplierStatus
    return _supplier_qs(scope).filter(status=SupplierStatus.ACTIVE, is_blocked_for_procurement=False).order_by("name", "id")


def get_recently_created_suppliers(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_recently_updated_suppliers(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_qs(scope).filter(updated_at__gte=start, updated_at__lte=end).order_by("-updated_at")


def get_suppliers_without_contacts(scope):
    return _supplier_qs(scope).filter(contacts__isnull=True).order_by("name", "id")


def get_suppliers_without_addresses(scope):
    return _supplier_qs(scope).filter(addresses__isnull=True).order_by("name", "id")


def get_suppliers_without_bank_accounts(scope):
    return _supplier_qs(scope).filter(bank_accounts__isnull=True).order_by("name", "id")


def get_suppliers_with_unverified_bank_accounts(scope):
    return _supplier_qs(scope).filter(bank_accounts__is_verified=False, bank_accounts__is_deleted=False).distinct().order_by("name", "id")


def get_suppliers_with_expiring_documents(scope, *, days=30):
    today = timezone.now().date()
    cutoff = today + timedelta(days=days)
    return _supplier_qs(scope).filter(documents__expires_at__gte=today, documents__expires_at__lte=cutoff, documents__is_deleted=False).distinct().order_by("name", "id")


def get_suppliers_with_expired_documents(scope):
    today = timezone.now().date()
    return _supplier_qs(scope).filter(documents__expires_at__lt=today, documents__is_deleted=False).distinct().order_by("name", "id")


def get_suppliers_with_pending_documents(scope):
    return _supplier_qs(scope).filter(documents__status="pending", documents__is_deleted=False).distinct().order_by("name", "id")


def get_suppliers_by_category(scope, *, category_id=None):
    qs = _supplier_qs(scope).filter(categories__isnull=False)
    if category_id: qs = qs.filter(categories__pk=category_id)
    return list(qs.values("categories__id", "categories__name").annotate(count=Count("id", distinct=True)).order_by("-count"))


def get_suppliers_by_tag(scope):
    return list(_supplier_qs(scope).exclude(tags=[]).values("tags").annotate(count=Count("id")).order_by("-count"))


def get_suppliers_by_capability(scope):
    return list(_supplier_qs(scope).exclude(capabilities=[]).values("capabilities").annotate(count=Count("id")).order_by("-count"))


def get_suppliers_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _supplier_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        blocked=Count("id", filter=Q(status="blocked")),
        archived=Count("id", filter=Q(status="archived")),
        preferred=Count("id", filter=Q(is_preferred=True)),
        blocked_for_procurement=Count("id", filter=Q(is_blocked_for_procurement=True)),
        low_risk=Count("id", filter=Q(risk_level="low")),
        medium_risk=Count("id", filter=Q(risk_level="medium")),
        high_risk=Count("id", filter=Q(risk_level="high")),
        critical_risk=Count("id", filter=Q(risk_level="critical")),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        updated_last_period=Count("id", filter=Q(updated_at__gte=start, updated_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_contacts(scope, *, role=None, supplier_id=None):
    qs = _contact_qs(scope)
    if role: qs = qs.filter(role=role)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("name", "id")


def get_primary_contacts(scope):
    return _contact_qs(scope).filter(is_primary=True).order_by("name", "id")


def get_contacts_by_role(scope):
    return list(_contact_qs(scope).values("role").annotate(count=Count("id")).order_by("role"))


def get_suppliers_without_primary_contact(scope):
    return _supplier_qs(scope).filter(contacts__is_primary=True, contacts__is_deleted=False).distinct().order_by("name", "id")


def get_contacts_summary(scope):
    qs = _contact_qs(scope)
    agg = qs.aggregate(total=Count("id"), primary=Count("id", filter=Q(is_primary=True)), notifying=Count("id", filter=Q(receives_notifications=True)))
    return {k: (v or 0) for k, v in agg.items()}


def get_addresses(scope, *, address_type=None, country=None):
    qs = _address_qs(scope)
    if address_type: qs = qs.filter(address_type=address_type)
    if country: qs = qs.filter(country=country)
    return qs.order_by("supplier_id", "address_type", "id")


def get_addresses_by_type(scope):
    return list(_address_qs(scope).values("address_type").annotate(count=Count("id")).order_by("address_type"))


def get_default_addresses(scope):
    return _address_qs(scope).filter(is_default=True).order_by("supplier_id")


def get_addresses_by_country(scope):
    return list(_address_qs(scope).values("country").annotate(count=Count("id")).order_by("-count"))


def get_suppliers_without_default_billing_address(scope):
    return _supplier_qs(scope).exclude(addresses__address_type="billing", addresses__is_default=True, addresses__is_deleted=False).order_by("name", "id")


def get_addresses_summary(scope):
    qs = _address_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        defaults=Count("id", filter=Q(is_default=True)),
        billing=Count("id", filter=Q(address_type="billing")),
        shipping=Count("id", filter=Q(address_type="shipping")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_documents(scope, *, document_type=None, status=None, supplier_id=None):
    qs = _document_qs(scope)
    if document_type: qs = qs.filter(document_type=document_type)
    if status: qs = qs.filter(status=status)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-created_at", "id")


def get_documents_by_status(scope):
    return list(_document_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_documents_by_type(scope):
    return list(_document_qs(scope).values("document_type").annotate(count=Count("id")).order_by("document_type"))


def get_pending_documents(scope):
    return _document_qs(scope).filter(status="pending").order_by("created_at")


def get_approved_documents(scope):
    return _document_qs(scope).filter(status="approved").order_by("created_at")


def get_rejected_documents(scope):
    return _document_qs(scope).filter(status="rejected").order_by("created_at")


def get_expired_documents(scope):
    today = timezone.now().date()
    return _document_qs(scope).filter(expires_at__lt=today).order_by("expires_at")


def get_expiring_soon_documents(scope, *, days=30):
    today = timezone.now().date()
    cutoff = today + timedelta(days=days)
    return _document_qs(scope).filter(expires_at__gte=today, expires_at__lte=cutoff).order_by("expires_at")


def get_documents_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    today = timezone.now().date()
    cutoff = today + timedelta(days=30)
    qs = _document_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status="pending")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        expired=Count("id", filter=Q(status="expired")),
        expiring_soon=Count("id", filter=Q(expires_at__gte=today, expires_at__lte=cutoff)),
        uploaded_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        total_size_bytes=Sum("size_bytes"),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_suppliers_missing_required_documents(scope):
    return _supplier_qs(scope).exclude(documents__status="approved", documents__is_deleted=False).order_by("name", "id")


def get_categories(scope, *, is_active=None):
    qs = _category_qs(scope)
    if is_active is not None: qs = qs.filter(is_active=is_active)
    return qs.order_by("name", "id")


def get_active_categories(scope):
    return _category_qs(scope).filter(is_active=True).order_by("name", "id")


def get_categories_with_supplier_counts(scope):
    return list(
        _category_qs(scope)
        .annotate(supplier_count=Count("suppliers", filter=Q(suppliers__is_deleted=False), distinct=True))
        .values("id", "name", "slug", "is_active", "supplier_count")
        .order_by("-supplier_count", "name")
    )


def get_categories_summary(scope):
    qs = _category_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(is_active=True)),
        inactive=Count("id", filter=Q(is_active=False)),
        with_parent=Count("id", filter=Q(parent__isnull=False)),
        root=Count("id", filter=Q(parent__isnull=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_bank_accounts(scope, *, account_type=None, currency=None, supplier_id=None):
    qs = _bank_account_qs(scope)
    if account_type: qs = qs.filter(account_type=account_type)
    if currency: qs = qs.filter(currency=currency)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-created_at", "id")


def get_bank_accounts_by_type(scope):
    return list(_bank_account_qs(scope).values("account_type").annotate(count=Count("id")).order_by("account_type"))


def get_bank_accounts_by_currency(scope):
    return list(_bank_account_qs(scope).values("currency").annotate(count=Count("id")).order_by("-count"))


def get_verified_bank_accounts(scope):
    return _bank_account_qs(scope).filter(is_verified=True).order_by("supplier_id")


def get_unverified_bank_accounts(scope):
    return _bank_account_qs(scope).filter(is_verified=False).order_by("supplier_id")


def get_primary_bank_accounts(scope):
    return _bank_account_qs(scope).filter(is_primary=True).order_by("supplier_id")


def get_bank_accounts_summary(scope):
    qs = _bank_account_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        verified=Count("id", filter=Q(is_verified=True)),
        unverified=Count("id", filter=Q(is_verified=False)),
        primary=Count("id", filter=Q(is_primary=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_notes(scope, *, visibility=None, supplier_id=None):
    qs = _note_qs(scope)
    if visibility: qs = qs.filter(visibility=visibility)
    if supplier_id: qs = qs.filter(supplier_id=supplier_id)
    return qs.order_by("-created_at", "id")


def get_pinned_notes(scope):
    return _note_qs(scope).filter(is_pinned=True).order_by("-created_at")


def get_notes_by_visibility(scope):
    return list(_note_qs(scope).values("visibility").annotate(count=Count("id")).order_by("visibility"))


def get_notes_summary(scope):
    qs = _note_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        pinned=Count("id", filter=Q(is_pinned=True)),
        internal=Count("id", filter=Q(visibility="internal")),
        restricted=Count("id", filter=Q(visibility="restricted")),
        finance=Count("id", filter=Q(visibility="finance")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_settings(scope):
    return _setting_qs(scope).order_by("key")


def get_disabled_settings(scope):
    return _setting_qs(scope).filter(is_enabled=False).order_by("key")


def get_settings_summary(scope):
    qs = _setting_qs(scope)
    agg = qs.aggregate(total=Count("id"), enabled=Count("id", filter=Q(is_enabled=True)), disabled=Count("id", filter=Q(is_enabled=False)))
    return {k: (v or 0) for k, v in agg.items()}


def get_quotas(scope):
    return _quota_qs(scope).order_by("key")


def get_exceeded_quotas(scope):
    return _quota_qs(scope).filter(limit__gt=0, used__gte=F("limit"))


def get_near_capacity_quotas(scope, *, threshold_pct=80):
    results = []
    for quota in _quota_qs(scope):
        if not quota.limit:
            continue
        pct = (quota.used / quota.limit) * 100
        if pct >= threshold_pct and not quota.is_exceeded:
            results.append(quota)
    return results


def get_quotas_summary(scope):
    qs = _quota_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        total_limit=Sum("limit"),
        total_used=Sum("used"),
        exceeded=Count("id", filter=Q(limit__gt=0, used__gte=F("limit"))),
        near_capacity=Count("id", filter=Q(limit__gt=0, used__gte=F("limit") * 0.8, used__lt=F("limit"))),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_audit_events(scope, *, action=None, actor_id=None, target_type=None, since=None):
    qs = _audit_qs(scope)
    if action: qs = qs.filter(action=action)
    if actor_id: qs = qs.filter(actor_id=actor_id)
    if target_type: qs = qs.filter(target_type=target_type)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "-id")


def get_activity_feed(scope, *, days=30, limit=50):
    start, end = date_bounds(scope, days=days)
    return list(_audit_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])


def get_security_audit_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    actions = [
        "supplier_blocked", "supplier_unblocked", "supplier_archived", "supplier_restored", "supplier_deleted",
        "supplier_document_approved", "supplier_document_rejected", "supplier_bank_account_verified",
        "supplier_bank_account_sensitive_access", "supplier_note_visibility_denied",
        "supplier_import_started", "supplier_import_completed", "supplier_import_failed",
        "supplier_export_started", "supplier_export_completed",
    ]
    return _audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_audit_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _audit_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return {
        "total": qs.count(),
        "security_total": get_security_audit_events(scope, days=days).count(),
        "top_actions": list(qs.values("action").annotate(count=Count("id")).order_by("-count")[:10]),
        "top_actors": list(qs.filter(actor__isnull=False).values("actor_id", "actor__email").annotate(count=Count("id")).order_by("-count")[:10]),
        "target_types": list(qs.values("target_type").annotate(count=Count("id")).order_by("-count")[:10]),
    }


def get_lifecycle_events(scope, *, days=30, limit=100):
    start, end = date_bounds(scope, days=days)
    actions = ["supplier_activated", "supplier_deactivated", "supplier_blocked", "supplier_unblocked", "supplier_archived", "supplier_restored"]
    return list(_audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])


def get_suppliers_activated_recently(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_qs(scope).filter(activated_at__gte=start, activated_at__lte=end).order_by("-activated_at")


def get_suppliers_blocked_recently(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_qs(scope).filter(blocked_at__gte=start, blocked_at__lte=end).order_by("-blocked_at")


def get_suppliers_archived_recently(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_qs(scope).filter(archived_at__gte=start, archived_at__lte=end).order_by("-archived_at")


def get_suppliers_restored_recently(scope, *, days=30):
    return get_lifecycle_events(scope, days=days, limit=500)