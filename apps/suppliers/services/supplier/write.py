# apps/suppliers/services/supplier/write.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import (
    SUPPLIER_STATUS_TRANSITIONS,
    SupplierAuditAction,
    SupplierCapability,
    SupplierStatus,
)
from apps.suppliers.exceptions import (
    SupplierArchivedError,
    SupplierBlockedError,
    SupplierInactiveError,
    SupplierNotFoundError,
    SupplierQuotaExceededError,
    SupplierValidationError,
)
from apps.suppliers.models import Supplier
from apps.suppliers.querysets.supplier import SupplierQuerySet
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.helpers import build_supplier_snapshot, coerce_dict, coerce_list
from apps.suppliers.services.permissions import (
    assert_can_create_supplier,
    assert_can_delete_supplier,
    assert_can_update_supplier,
    assert_supplier_mutable,
    assert_supplier_not_deleted,
)
from apps.suppliers.services.supplier.validate import (
    validate_supplier_categories,
    validate_supplier_payload,
    validate_supplier_settings_compliance,
)

__all__ = [
    "add_supplier_capability",
    "add_supplier_tag",
    "archive_supplier_record",
    "bulk_update_suppliers",
    "create_supplier",
    "delete_supplier",
    "link_supplier_categories",
    "remove_supplier_capability",
    "remove_supplier_tag",
    "restore_supplier_record",
    "set_preferred_supplier",
    "set_supplier_metadata",
    "soft_delete_supplier",
    "unlink_supplier_categories",
    "unset_preferred_supplier",
    "update_supplier",
    "update_supplier_status",
]


@transaction.atomic
def create_supplier(*, context, payload, request=None, metadata=None):
    assert_can_create_supplier(context)
    from apps.suppliers.models import SupplierQuota
    from apps.suppliers.constants import SupplierQuotaKey
    if not SupplierQuota.objects.has_capacity(context.tenant, SupplierQuotaKey.MAX_SUPPLIERS, increment=1):
        raise SupplierQuotaExceededError(details={"key": SupplierQuotaKey.MAX_SUPPLIERS})
    data = validate_supplier_payload(tenant=context.tenant, payload=payload, require_code=True)
    categories = validate_supplier_categories(tenant=context.tenant, category_ids=data.pop("category_ids", []) or data.pop("categories", []))
    supplier = Supplier(
        tenant=context.tenant,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        **{k: v for k, v in data.items() if hasattr(Supplier, k)},
    )
    supplier.full_clean()
    supplier.save()
    if categories:
        supplier.categories.set(categories)
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_SUPPLIERS, 1)
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CREATED,
        metadata={**(metadata or {}), "categories": [str(c.pk) for c in categories]},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def update_supplier(*, context, supplier, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    before = build_supplier_snapshot(supplier)
    data = validate_supplier_payload(tenant=context.tenant, payload=payload, instance=supplier, require_code=False)
    categories = None
    if "category_ids" in payload or "categories" in payload:
        raw = payload.get("category_ids", payload.get("categories", []))
        categories = validate_supplier_categories(tenant=context.tenant, category_ids=raw)
    for field, value in data.items():
        if hasattr(supplier, field):
            setattr(supplier, field, value)
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.full_clean()
    supplier.save()
    if categories is not None:
        supplier.categories.set(categories)
    validate_supplier_settings_compliance(tenant=context.tenant, payload=payload, instance=supplier)
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def bulk_update_suppliers(*, context, updates, request=None, metadata=None):
    assert_can_update_supplier(context)
    results = []
    for entry in updates or []:
        supplier_id = entry.get("id") or entry.get("pk")
        if not supplier_id:
            raise SupplierValidationError(details={"reason": "bulk_update_missing_id"})
        supplier = Supplier.objects.for_tenant(context.tenant).active().filter(pk=supplier_id).first()
        if supplier is None:
            raise SupplierNotFoundError(details={"supplier_id": str(supplier_id)})
        payload = {k: v for k, v in entry.items() if k not in {"id", "pk"}}
        results.append(update_supplier(context=context, supplier=supplier, payload=payload, request=request, metadata=metadata))
    return results


@transaction.atomic
def update_supplier_status(*, context, supplier, target_status, request=None, metadata=None, extra=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if target_status not in SupplierStatus.values:
        raise SupplierValidationError(details={"reason": "invalid_target_status", "target_status": target_status})
    allowed = SUPPLIER_STATUS_TRANSITIONS.get(supplier.status, frozenset())
    if target_status not in allowed:
        from apps.suppliers.exceptions import SupplierStateTransitionError
        raise SupplierStateTransitionError(
            details={"from_status": supplier.status, "to_status": target_status, "allowed": sorted(allowed)}
        )
    before = build_supplier_snapshot(supplier)
    supplier.status = target_status
    if target_status == SupplierStatus.ACTIVE:
        supplier.activated_at = timezone.now()
        supplier.blocked_at = None
        supplier.is_blocked_for_procurement = False
    elif target_status == SupplierStatus.BLOCKED:
        supplier.blocked_at = timezone.now()
        supplier.is_blocked_for_procurement = True
    elif target_status == SupplierStatus.ARCHIVED:
        supplier.archived_at = timezone.now()
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["status", "activated_at", "blocked_at", "archived_at", "is_blocked_for_procurement", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.STATUS_CHANGED,
        before=before,
        metadata={**(metadata or {}), **(extra or {}), "target_status": target_status},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def archive_supplier_record(*, context, supplier, request=None, metadata=None):
    return update_supplier_status(
        context=context,
        supplier=supplier,
        target_status=SupplierStatus.ARCHIVED,
        request=request,
        metadata=metadata,
        extra={"event": SupplierAuditAction.ARCHIVED},
    )


@transaction.atomic
def restore_supplier_record(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    if supplier is None:
        raise SupplierArchivedError(details={"reason": "supplier_missing"})
    if supplier.status != SupplierStatus.ARCHIVED and not supplier.is_deleted:
        raise SupplierArchivedError(details={"reason": "not_archived", "status": supplier.status})
    from apps.suppliers.exceptions import SupplierRestoreConflictError
    conflicting = Supplier.objects.for_tenant(context.tenant).active().with_code(supplier.code).exclude(pk=supplier.pk)
    if conflicting.exists():
        raise SupplierRestoreConflictError(details={"reason": "code_conflict", "code": supplier.code})
    before = build_supplier_snapshot(supplier)
    supplier.status = SupplierStatus.DRAFT
    supplier.archived_at = None
    supplier.is_deleted = False
    supplier.deleted_at = None
    supplier.deleted_by = None
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["status", "archived_at", "is_deleted", "deleted_at", "deleted_by", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.RESTORED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def soft_delete_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_delete_supplier(context)
    if supplier is None:
        raise SupplierNotFoundError(details={"reason": "supplier_missing"})
    before = build_supplier_snapshot(supplier)
    supplier.soft_delete(by=getattr(context.actor, "user", None))
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def delete_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_delete_supplier(context)
    if supplier is None:
        raise SupplierNotFoundError(details={"reason": "supplier_missing"})
    if supplier.contacts.active().exists() or supplier.addresses.active().exists() or supplier.documents.active().exists() or supplier.bank_accounts.active().exists():
        from apps.suppliers.exceptions import SupplierDeleteProtectedError
        raise SupplierDeleteProtectedError(details={"reason": "dependent_records_exist", "supplier_id": str(supplier.pk)})
    return soft_delete_supplier(context=context, supplier=supplier, request=request, metadata=metadata)


@transaction.atomic
def set_preferred_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if supplier.is_preferred:
        return supplier
    before = build_supplier_snapshot(supplier)
    supplier.is_preferred = True
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["is_preferred", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "preferred": True},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def unset_preferred_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if not supplier.is_preferred:
        return supplier
    before = build_supplier_snapshot(supplier)
    supplier.is_preferred = False
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["is_preferred", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "preferred": False},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def add_supplier_capability(*, context, supplier, capability, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if capability not in SupplierCapability.values:
        raise SupplierValidationError(details={"reason": "invalid_capability", "capability": capability})
    current = coerce_list(supplier.capabilities)
    if capability in current:
        return supplier
    before = build_supplier_snapshot(supplier)
    current.append(capability)
    supplier.capabilities = current
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["capabilities", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "capability_added": capability},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def remove_supplier_capability(*, context, supplier, capability, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    current = coerce_list(supplier.capabilities)
    if capability not in current:
        return supplier
    before = build_supplier_snapshot(supplier)
    current = [c for c in current if c != capability]
    supplier.capabilities = current
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["capabilities", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "capability_removed": capability},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def add_supplier_tag(*, context, supplier, tag, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    from apps.suppliers.validators import validate_supplier_tags
    cleaned = validate_supplier_tags(list(coerce_list(supplier.tags)) + [tag])
    if cleaned == list(coerce_list(supplier.tags)):
        return supplier
    before = build_supplier_snapshot(supplier)
    supplier.tags = cleaned
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["tags", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "tag_added": str(tag)},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def remove_supplier_tag(*, context, supplier, tag, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    current = coerce_list(supplier.tags)
    target = str(tag).strip().lower()
    new_tags = [t for t in current if str(t).strip().lower() != target]
    if new_tags == current:
        return supplier
    before = build_supplier_snapshot(supplier)
    supplier.tags = new_tags
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["tags", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "tag_removed": str(tag)},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def set_supplier_metadata(*, context, supplier, metadata_payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    from apps.suppliers.validators import validate_supplier_custom_fields
    cleaned = validate_supplier_custom_fields(metadata_payload)
    before = build_supplier_snapshot(supplier)
    supplier.custom_fields = cleaned
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["custom_fields", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def link_supplier_categories(*, context, supplier, category_ids, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    categories = validate_supplier_categories(tenant=context.tenant, category_ids=category_ids)
    before = build_supplier_snapshot(supplier)
    supplier.categories.add(*categories)
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "linked_category_ids": [str(c.pk) for c in categories]},
        request=request or context.request,
    )
    return supplier


@transaction.atomic
def unlink_supplier_categories(*, context, supplier, category_ids, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    categories = validate_supplier_categories(tenant=context.tenant, category_ids=category_ids)
    before = build_supplier_snapshot(supplier)
    supplier.categories.remove(*categories)
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        before=before,
        metadata={**(metadata or {}), "unlinked_category_ids": [str(c.pk) for c in categories]},
        request=request or context.request,
    )
    return supplier