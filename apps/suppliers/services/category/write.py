# apps/suppliers/services/category/write.py

from django.db import transaction

from apps.suppliers.constants import SupplierAuditAction
from apps.suppliers.exceptions import SupplierCategoryNotFoundError
from apps.suppliers.models import SupplierCategory
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.category.validate import (
    validate_category_delete,
    validate_category_parent,
    validate_category_payload,
)
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_manage_categories

__all__ = [
    "create_category",
    "delete_category",
    "move_category",
    "restore_category",
    "update_category",
]


@transaction.atomic
def create_category(*, context, payload, request=None, metadata=None):
    assert_can_manage_categories(context)
    data = validate_category_payload(tenant=context.tenant, payload=payload)
    parent = None
    if payload.get("parent_id"):
        parent = SupplierCategory.objects.for_tenant(context.tenant).active().filter(pk=payload["parent_id"]).first()
        if parent is None:
            raise SupplierCategoryNotFoundError(details={"parent_id": str(payload["parent_id"])})
        validate_category_parent(tenant=context.tenant, parent=parent)
    category = SupplierCategory(
        tenant=context.tenant,
        parent=parent,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        **{k: v for k, v in data.items() if hasattr(SupplierCategory, k)},
    )
    category.full_clean()
    category.save()
    SupplierAudit.record_category(
        category=category,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CATEGORY_CREATED,
        metadata=metadata,
        request=request or context.request,
    )
    return category


@transaction.atomic
def update_category(*, context, category, payload, request=None, metadata=None):
    assert_can_manage_categories(context)
    if category is None:
        raise SupplierCategoryNotFoundError(details={"reason": "category_missing"})
    before = build_supplier_snapshot(category)
    data = validate_category_payload(tenant=context.tenant, payload=payload, instance=category)
    for field, value in data.items():
        if hasattr(category, field):
            setattr(category, field, value)
    category.updated_by = getattr(context.actor, "user", None)
    category.full_clean()
    category.save()
    SupplierAudit.record_category(
        category=category,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CATEGORY_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return category


@transaction.atomic
def move_category(*, context, category, parent_id, request=None, metadata=None):
    assert_can_manage_categories(context)
    if category is None:
        raise SupplierCategoryNotFoundError(details={"reason": "category_missing"})
    parent = None
    if parent_id:
        parent = SupplierCategory.objects.for_tenant(context.tenant).active().filter(pk=parent_id).first()
        if parent is None:
            raise SupplierCategoryNotFoundError(details={"parent_id": str(parent_id)})
    validate_category_parent(tenant=context.tenant, category=category, parent=parent)
    before = build_supplier_snapshot(category)
    category.parent = parent
    category.updated_by = getattr(context.actor, "user", None)
    category.save(update_fields=["parent", "updated_by", "updated_at"])
    SupplierAudit.record_category(
        category=category,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CATEGORY_UPDATED,
        before=before,
        metadata={**(metadata or {}), "parent_id": str(parent.pk) if parent else None},
        request=request or context.request,
    )
    return category


@transaction.atomic
def delete_category(*, context, category, request=None, metadata=None):
    assert_can_manage_categories(context)
    if category is None:
        raise SupplierCategoryNotFoundError(details={"reason": "category_missing"})
    validate_category_delete(category=category)
    before = build_supplier_snapshot(category)
    category.soft_delete(by=getattr(context.actor, "user", None))
    SupplierAudit.record_category(
        category=category,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CATEGORY_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return category


@transaction.atomic
def restore_category(*, context, category, request=None, metadata=None):
    assert_can_manage_categories(context)
    if category is None:
        raise SupplierCategoryNotFoundError(details={"reason": "category_missing"})
    if not category.is_deleted:
        return category
    before = build_supplier_snapshot(category)
    category.restore()
    category.updated_by = getattr(context.actor, "user", None)
    category.save(update_fields=["updated_by", "updated_at"])
    SupplierAudit.record_category(
        category=category,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.CATEGORY_UPDATED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return category