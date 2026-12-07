# apps/suppliers/services/contact/write.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierQuotaKey
from apps.suppliers.exceptions import (
    SupplierContactDeleteProtectedError,
    SupplierContactNotFoundError,
    SupplierContactPrimaryConflictError,
    SupplierValidationError,
)
from apps.suppliers.models import Supplier, SupplierContact, SupplierQuota
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.contact.validate import (
    validate_contact_payload,
    validate_primary_contact_transition,
    validate_supplier_contact_quota,
)
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import (
    assert_can_update_supplier,
    assert_supplier_mutable,
    assert_supplier_not_deleted,
)

__all__ = [
    "create_contact",
    "delete_contact",
    "mark_contact_notify",
    "restore_contact",
    "set_primary_contact",
    "unset_primary_contact",
    "update_contact",
]


@transaction.atomic
def create_contact(*, context, supplier, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    validate_supplier_contact_quota(tenant=context.tenant, supplier=supplier)
    data = validate_contact_payload(tenant=context.tenant, supplier=supplier, payload=payload)
    make_primary = bool(data.pop("is_primary", False))
    contact = SupplierContact(
        tenant=context.tenant,
        supplier=supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        **{k: v for k, v in data.items() if hasattr(SupplierContact, k)},
    )
    contact.full_clean()
    contact.save()
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER, 1)
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_CREATED,
        metadata=metadata,
        request=request or context.request,
    )
    if make_primary:
        set_primary_contact(context=context, supplier=supplier, contact=contact, request=request, metadata=metadata)
    return contact


@transaction.atomic
def update_contact(*, context, contact, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    assert_supplier_mutable(contact.supplier)
    before = build_supplier_snapshot(contact)
    data = validate_contact_payload(tenant=context.tenant, supplier=contact.supplier, payload=payload, instance=contact)
    for field, value in data.items():
        if hasattr(contact, field):
            setattr(contact, field, value)
    contact.updated_by = getattr(context.actor, "user", None)
    contact.full_clean()
    contact.save()
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return contact


@transaction.atomic
def delete_contact(*, context, contact, request=None, metadata=None):
    assert_can_update_supplier(context)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    before = build_supplier_snapshot(contact)
    contact.soft_delete(by=getattr(context.actor, "user", None))
    SupplierQuota.objects.decrement_usage(context.tenant, SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER, 1)
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return contact


@transaction.atomic
def restore_contact(*, context, contact, request=None, metadata=None):
    assert_can_update_supplier(context)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    if not contact.is_deleted:
        return contact
    before = build_supplier_snapshot(contact)
    contact.restore()
    contact.updated_by = getattr(context.actor, "user", None)
    contact.save(update_fields=["updated_by", "updated_at"])
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER, 1)
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return contact


@transaction.atomic
def set_primary_contact(*, context, supplier, contact, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    validate_primary_contact_transition(tenant=context.tenant, supplier=supplier, contact=contact, make_primary=True)
    from apps.suppliers.models import SupplierSetting
    from apps.suppliers.constants import SupplierSettingKey
    allow_multiple = SupplierSetting.objects.get_value(context.tenant, SupplierSettingKey.ALLOW_MULTIPLE_PRIMARY_CONTACTS, default=False)
    before = build_supplier_snapshot(contact)
    if not allow_multiple:
        SupplierContact.objects.for_tenant(context.tenant).active().for_supplier(supplier).primary().exclude(pk=contact.pk).update(
            is_primary=False, updated_at=timezone.now(), updated_by=getattr(context.actor, "user", None)
        )
    contact.is_primary = True
    contact.updated_by = getattr(context.actor, "user", None)
    contact.save(update_fields=["is_primary", "updated_by", "updated_at"])
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_SET_PRIMARY,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return contact


@transaction.atomic
def unset_primary_contact(*, context, supplier, contact, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    before = build_supplier_snapshot(contact)
    contact.is_primary = False
    contact.updated_by = getattr(context.actor, "user", None)
    contact.save(update_fields=["is_primary", "updated_by", "updated_at"])
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "primary": False},
        request=request or context.request,
    )
    return contact


@transaction.atomic
def mark_contact_notify(*, context, contact, enabled=True, request=None, metadata=None):
    assert_can_update_supplier(context)
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_missing"})
    before = build_supplier_snapshot(contact)
    contact.receives_notifications = bool(enabled)
    contact.updated_by = getattr(context.actor, "user", None)
    contact.save(update_fields=["receives_notifications", "updated_by", "updated_at"])
    SupplierAudit.record_contact(
        contact=contact,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CONTACT_UPDATED,
        before=before,
        metadata={**(metadata or {}), "receives_notifications": contact.receives_notifications},
        request=request or context.request,
    )
    return contact