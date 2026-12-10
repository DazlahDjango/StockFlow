# apps/suppliers/tests/services/test_lifecycle_services.py

import pytest

from apps.suppliers.constants import SupplierStatus
from apps.suppliers.exceptions import SupplierStateTransitionError
from apps.suppliers.services.context import get_context
from apps.suppliers.services.lifecycle import (
    activate_supplier,
    archive_supplier,
    block_supplier,
    can_transition,
    deactivate_supplier,
    resolve_target_status,
    restore_supplier,
    transition_supplier_status,
    unblock_supplier,
    validate_supplier_status_transition,
)

__all__ = [
    "test_activate_supplier",
    "test_deactivate_supplier",
    "test_block_and_unblock_supplier",
    "test_archive_supplier",
    "test_restore_supplier",
    "test_can_transition_returns_bool",
    "test_resolve_target_status_maps_actions",
    "test_transition_supplier_status_writes_audit",
    "test_validate_supplier_status_transition_raises",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_activate_supplier(actor, tenant, supplier):
    updated = activate_supplier(context=_ctx(actor, tenant), supplier=supplier)
    assert updated.status == SupplierStatus.ACTIVE
    assert updated.activated_at is not None


def test_deactivate_supplier(actor, tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    updated = deactivate_supplier(context=_ctx(actor, tenant), supplier=supplier)
    assert updated.status == SupplierStatus.INACTIVE


def test_block_and_unblock_supplier(actor, tenant, supplier):
    supplier.status = SupplierStatus.ACTIVE
    supplier.save()
    blocked = block_supplier(context=_ctx(actor, tenant), supplier=supplier, reason="Payment default")
    assert blocked.status == SupplierStatus.BLOCKED
    assert blocked.blocked_reason == "Payment default"
    unblocked = unblock_supplier(context=_ctx(actor, tenant), supplier=blocked)
    assert unblocked.status == SupplierStatus.ACTIVE


def test_archive_supplier(actor, tenant, supplier):
    updated = archive_supplier(context=_ctx(actor, tenant), supplier=supplier)
    assert updated.status == SupplierStatus.ARCHIVED
    assert updated.archived_at is not None


def test_restore_supplier(actor, tenant, supplier):
    supplier.status = SupplierStatus.ARCHIVED
    supplier.save()
    updated = restore_supplier(context=_ctx(actor, tenant), supplier=supplier)
    assert updated.status == SupplierStatus.DRAFT


def test_can_transition_returns_bool(actor, tenant, supplier):
    assert can_transition(supplier, SupplierStatus.ACTIVE) is True
    assert can_transition(supplier, SupplierStatus.ARCHIVED) is True
    assert can_transition(supplier, SupplierStatus.BLOCKED) is False


def test_resolve_target_status_maps_actions():
    assert resolve_target_status(SupplierStatus.DRAFT, "activate") == SupplierStatus.ACTIVE
    assert resolve_target_status(SupplierStatus.DRAFT, "deactivate") == SupplierStatus.INACTIVE
    assert resolve_target_status(SupplierStatus.ACTIVE, "block") == SupplierStatus.BLOCKED
    assert resolve_target_status(SupplierStatus.ACTIVE, "archive") == SupplierStatus.ARCHIVED


def test_transition_supplier_status_writes_audit(actor, tenant, supplier):
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier").count()
    transition_supplier_status(
        context=_ctx(actor, tenant),
        supplier=supplier,
        target_status=SupplierStatus.ACTIVE,
        event_code="supplier_activated",
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier").count() > before


def test_validate_supplier_status_transition_raises(actor, tenant, supplier):
    with pytest.raises(SupplierStateTransitionError):
        validate_supplier_status_transition(supplier, SupplierStatus.BLOCKED)