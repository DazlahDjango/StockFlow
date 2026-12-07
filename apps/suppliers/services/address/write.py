# apps/suppliers/services/address/write.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierQuotaKey
from apps.suppliers.exceptions import (
    SupplierAddressDefaultConflictError,
    SupplierAddressNotFoundError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierAddress, SupplierQuota
from apps.suppliers.services.address.validate import (
    validate_address_default_transition,
    validate_address_payload,
    validate_supplier_address_quota,
)
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = [
    "create_address",
    "delete_address",
    "restore_address",
    "set_default_address",
    "unset_default_address",
    "update_address",
]


@transaction.atomic
def create_address(*, context, supplier, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    validate_supplier_address_quota(tenant=context.tenant, supplier=supplier)
    data = validate_address_payload(tenant=context.tenant, supplier=supplier, payload=payload)
    make_default = bool(data.pop("is_default", False))
    address = SupplierAddress(
        tenant=context.tenant,
        supplier=supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        **{k: v for k, v in data.items() if hasattr(SupplierAddress, k)},
    )
    address.full_clean()
    address.save()
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER, 1)
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_CREATED,
        metadata=metadata,
        request=request or context.request,
    )
    if make_default:
        set_default_address(context=context, supplier=supplier, address=address, request=request, metadata=metadata)
    return address


@transaction.atomic
def update_address(*, context, address, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_missing"})
    assert_supplier_mutable(address.supplier)
    before = build_supplier_snapshot(address)
    data = validate_address_payload(tenant=context.tenant, supplier=address.supplier, payload=payload, instance=address)
    for field, value in data.items():
        if hasattr(address, field):
            setattr(address, field, value)
    address.updated_by = getattr(context.actor, "user", None)
    address.full_clean()
    address.save()
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return address


@transaction.atomic
def delete_address(*, context, address, request=None, metadata=None):
    assert_can_update_supplier(context)
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_missing"})
    before = build_supplier_snapshot(address)
    address.soft_delete(by=getattr(context.actor, "user", None))
    SupplierQuota.objects.decrement_usage(context.tenant, SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER, 1)
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return address


@transaction.atomic
def restore_address(*, context, address, request=None, metadata=None):
    assert_can_update_supplier(context)
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_missing"})
    if not address.is_deleted:
        return address
    before = build_supplier_snapshot(address)
    address.restore()
    address.updated_by = getattr(context.actor, "user", None)
    address.save(update_fields=["updated_by", "updated_at"])
    SupplierQuota.objects.increment_usage(context.tenant, SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER, 1)
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_UPDATED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return address


@transaction.atomic
def set_default_address(*, context, supplier, address, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_missing"})
    validate_address_default_transition(tenant=context.tenant, supplier=supplier, address=address, make_default=True)
    SupplierAddress.objects.for_tenant(context.tenant).active_for_supplier(supplier).default_for_type(address.address_type).exclude(pk=address.pk).update(
        is_default=False, updated_at=timezone.now(), updated_by=getattr(context.actor, "user", None)
    )
    before = build_supplier_snapshot(address)
    address.is_default = True
    address.updated_by = getattr(context.actor, "user", None)
    address.save(update_fields=["is_default", "updated_by", "updated_at"])
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_default": True},
        request=request or context.request,
    )
    return address


@transaction.atomic
def unset_default_address(*, context, supplier, address, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_missing"})
    before = build_supplier_snapshot(address)
    address.is_default = False
    address.updated_by = getattr(context.actor, "user", None)
    address.save(update_fields=["is_default", "updated_by", "updated_at"])
    SupplierAudit.record_address(
        address=address,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.ADDRESS_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_default": False},
        request=request or context.request,
    )
    return address