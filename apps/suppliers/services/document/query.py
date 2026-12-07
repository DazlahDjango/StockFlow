# apps/suppliers/services/document/query.py

from datetime import timedelta

from django.utils import timezone

from apps.suppliers.constants import SupplierDocumentStatus, SupplierDocumentType
from apps.suppliers.exceptions import SupplierDocumentNotFoundError
from apps.suppliers.models import SupplierDocument
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = [
    "get_document",
    "list_documents",
    "list_expired_documents",
    "list_expiring_documents",
    "list_pending_documents",
    "search_documents",
]


def get_document(*, context, document_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierDocument.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    document = qs.filter(pk=document_id).first()
    if document is None:
        raise SupplierDocumentNotFoundError(details={"document_id": str(document_id)})
    return document


def list_documents(*, context, supplier, document_type=None, status=None, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierDocument.objects.for_tenant(context.tenant)
    if include_deleted:
        qs = qs.all_objects.filter(supplier=supplier)
    else:
        qs = qs.active_for_supplier(supplier)
    if document_type:
        qs = qs.with_type(document_type)
    if status:
        qs = qs.with_status(status)
    return qs.ordered()


def list_pending_documents(*, context, supplier):
    assert_can_view_supplier(context)
    return SupplierDocument.objects.for_tenant(context.tenant).active_for_supplier(supplier).pending().ordered()


def list_expiring_documents(*, context, supplier, days=30):
    assert_can_view_supplier(context)
    return SupplierDocument.objects.for_tenant(context.tenant).active_for_supplier(supplier).expiring_within_days(days).ordered()


def list_expired_documents(*, context, supplier):
    assert_can_view_supplier(context)
    return SupplierDocument.objects.for_tenant(context.tenant).active_for_supplier(supplier).already_expired().ordered()


def search_documents(*, context, supplier, term, limit=25):
    assert_can_view_supplier(context)
    qs = SupplierDocument.objects.for_tenant(context.tenant).active_for_supplier(supplier).search_documents(term)
    return list(qs[: max(int(limit or 25), 1)])