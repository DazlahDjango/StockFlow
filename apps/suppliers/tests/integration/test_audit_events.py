# apps/suppliers/tests/integration/test_audit_events.py

from apps.common.models import AuditEvent
from apps.suppliers.services.context import get_context

__all__ = [
    "test_create_supplier_writes_audit_event",
    "test_update_supplier_writes_audit_event",
    "test_archive_supplier_writes_audit_event",
    "test_contact_creation_writes_audit_event",
    "test_address_creation_writes_audit_event",
    "test_document_upload_writes_audit_event",
    "test_note_creation_writes_audit_event",
    "test_audit_event_records_before_after_snapshots",
    "test_audit_event_tenant_scoped",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_supplier_writes_audit_event(actor, tenant):
    from apps.suppliers.services.supplier import create_supplier
    create_supplier(
        context=_ctx(actor, tenant),
        payload={"name": "Audit Supplier", "code": "AUD-001", "slug": "audit-supplier"},
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier", action="create").exists()


def test_update_supplier_writes_audit_event(actor, tenant, supplier):
    from apps.suppliers.services.supplier import update_supplier
    update_supplier(context=_ctx(actor, tenant), supplier=supplier, payload={"name": "Audited Name"})
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier", target_id=str(supplier.pk), action="update").exists()


def test_archive_supplier_writes_audit_event(actor, tenant, supplier):
    from apps.suppliers.services.lifecycle import archive_supplier
    archive_supplier(context=_ctx(actor, tenant), supplier=supplier)
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier", target_id=str(supplier.pk)).exists()


def test_contact_creation_writes_audit_event(actor, tenant, supplier):
    from apps.suppliers.services.contact import create_contact
    create_contact(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={"name": "Audit Contact", "email": "audit-contact@vendor.local"},
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier_contact").exists()


def test_address_creation_writes_audit_event(actor, tenant, supplier):
    from apps.suppliers.services.address import create_address
    create_address(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={"line1": "1 Audit Way", "city": "Nairobi", "country": "KE"},
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier_address").exists()


def test_document_upload_writes_audit_event(actor, tenant, supplier):
    from django.core.files.uploadedfile import SimpleUploadedFile
    from apps.suppliers.services.document import upload_document
    file_obj = SimpleUploadedFile("audit.txt", b"audit content", content_type="text/plain")
    upload_document(
        context=_ctx(actor, tenant),
        supplier=supplier,
        file_obj=file_obj,
        payload={"title": "Audit Doc", "document_type": "other"},
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier_document").exists()


def test_note_creation_writes_audit_event(actor, tenant, supplier):
    from apps.suppliers.services.note import create_note
    create_note(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={"title": "Audit Note", "body": "Body"},
    )
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier_note").exists()


def test_audit_event_records_before_after_snapshots(actor, tenant, supplier):
    from apps.suppliers.services.supplier import update_supplier
    before_name = supplier.name
    update_supplier(context=_ctx(actor, tenant), supplier=supplier, payload={"name": "Snapshot Name"})
    event = AuditEvent.objects.filter(
        tenant=tenant,
        target_type="supplier.supplier",
        target_id=str(supplier.pk),
        action="update",
    ).first()
    assert event is not None
    assert event.before is not None
    assert event.after is not None
    assert event.before.get("name") == before_name
    assert event.after.get("name") == "Snapshot Name"


def test_audit_event_tenant_scoped(actor, tenant, other_tenant, supplier, other_supplier):
    from apps.suppliers.services.supplier import update_supplier
    update_supplier(context=_ctx(actor, tenant), supplier=supplier, payload={"name": "Scoped Name"})
    assert AuditEvent.objects.filter(tenant=tenant, target_type="supplier.supplier", target_id=str(supplier.pk)).exists()
    assert not AuditEvent.objects.filter(tenant=other_tenant, target_type="supplier.supplier", target_id=str(supplier.pk)).exists()