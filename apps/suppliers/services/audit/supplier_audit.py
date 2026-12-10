# apps/suppliers/services/audit/supplier_audit.py

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event
from apps.suppliers.constants import SupplierAuditAction

__all__ = ["SupplierAudit", "SUPPLIER_AUDIT_TARGET_PREFIX"]

SUPPLIER_AUDIT_TARGET_PREFIX = "supplier"

_DOCUMENT_DOWNLOADED_ACTION = getattr(AuditAction, "VIEW", None) or getattr(AuditAction, "READ", None) or getattr(AuditAction, "ACCESS", None) or AuditAction.UPDATE

_FALLBACK_ACTIONS = {
    SupplierAuditAction.CREATED: AuditAction.CREATE,
    SupplierAuditAction.UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.STATUS_CHANGED: AuditAction.UPDATE,
    SupplierAuditAction.ACTIVATED: AuditAction.UPDATE,
    SupplierAuditAction.DEACTIVATED: AuditAction.UPDATE,
    SupplierAuditAction.BLOCKED: AuditAction.UPDATE,
    SupplierAuditAction.UNBLOCKED: AuditAction.UPDATE,
    SupplierAuditAction.ARCHIVED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.RESTORED: AuditAction.RESTORE,
    SupplierAuditAction.DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.CONTACT_CREATED: AuditAction.CREATE,
    SupplierAuditAction.CONTACT_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.CONTACT_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.CONTACT_SET_PRIMARY: AuditAction.UPDATE,
    SupplierAuditAction.ADDRESS_CREATED: AuditAction.CREATE,
    SupplierAuditAction.ADDRESS_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.ADDRESS_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.DOCUMENT_UPLOADED: AuditAction.CREATE,
    SupplierAuditAction.DOCUMENT_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.DOCUMENT_REPLACED: AuditAction.UPDATE,
    SupplierAuditAction.DOCUMENT_APPROVED: AuditAction.UPDATE,
    SupplierAuditAction.DOCUMENT_REJECTED: AuditAction.UPDATE,
    SupplierAuditAction.DOCUMENT_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.DOCUMENT_DOWNLOADED: _DOCUMENT_DOWNLOADED_ACTION,
    SupplierAuditAction.BANK_ACCOUNT_CREATED: AuditAction.CREATE,
    SupplierAuditAction.BANK_ACCOUNT_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.BANK_ACCOUNT_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.BANK_ACCOUNT_VERIFIED: AuditAction.UPDATE,
    SupplierAuditAction.CATEGORY_CREATED: AuditAction.CREATE,
    SupplierAuditAction.CATEGORY_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.CATEGORY_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.NOTE_CREATED: AuditAction.CREATE,
    SupplierAuditAction.NOTE_UPDATED: AuditAction.UPDATE,
    SupplierAuditAction.NOTE_DELETED: AuditAction.SOFT_DELETE,
    SupplierAuditAction.IMPORT_STARTED: AuditAction.IMPORT,
    SupplierAuditAction.IMPORT_COMPLETED: AuditAction.IMPORT,
    SupplierAuditAction.IMPORT_FAILED: AuditAction.IMPORT,
    SupplierAuditAction.EXPORT_STARTED: AuditAction.EXPORT,
    SupplierAuditAction.EXPORT_COMPLETED: AuditAction.EXPORT,
}


class SupplierAudit:
    TARGET_SUPPLIER = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier"
    TARGET_SUPPLIER_CONTACT = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_contact"
    TARGET_SUPPLIER_ADDRESS = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_address"
    TARGET_SUPPLIER_DOCUMENT = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_document"
    TARGET_SUPPLIER_CATEGORY = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_category"
    TARGET_SUPPLIER_BANK_ACCOUNT = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_bank_account"
    TARGET_SUPPLIER_NOTE = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_note"
    TARGET_SUPPLIER_SETTING = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_setting"
    TARGET_SUPPLIER_QUOTA = f"{SUPPLIER_AUDIT_TARGET_PREFIX}.supplier_quota"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"supplier_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        kwargs = {
            "action": cls._resolve_action(event_code),
            "actor": actor,
            "tenant": tenant,
            "before": before,
            "after": after,
            "metadata": cls._base_metadata(event_code, metadata),
            "request": request,
        }
        if target_type and target_id:
            kwargs["target_type"] = target_type
            kwargs["target_id"] = target_id
        return record_audit(**kwargs)

    @classmethod
    def record_supplier(cls, *, supplier, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or supplier.tenant,
            target_type=cls.TARGET_SUPPLIER,
            target_id=str(supplier.pk),
            before=before,
            after=supplier,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_contact(cls, *, contact, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or contact.tenant,
            target_type=cls.TARGET_SUPPLIER_CONTACT,
            target_id=str(contact.pk),
            before=before,
            after=contact,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_address(cls, *, address, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or address.tenant,
            target_type=cls.TARGET_SUPPLIER_ADDRESS,
            target_id=str(address.pk),
            before=before,
            after=address,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_document(cls, *, document, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or document.tenant,
            target_type=cls.TARGET_SUPPLIER_DOCUMENT,
            target_id=str(document.pk),
            before=before,
            after=document,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_category(cls, *, category, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or category.tenant,
            target_type=cls.TARGET_SUPPLIER_CATEGORY,
            target_id=str(category.pk),
            before=before,
            after=category,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_bank_account(cls, *, bank_account, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or bank_account.tenant,
            target_type=cls.TARGET_SUPPLIER_BANK_ACCOUNT,
            target_id=str(bank_account.pk),
            before=before,
            after=bank_account,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_note(cls, *, note, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or note.tenant,
            target_type=cls.TARGET_SUPPLIER_NOTE,
            target_id=str(note.pk),
            before=before,
            after=note,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_setting(cls, *, setting, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or setting.tenant,
            target_type=cls.TARGET_SUPPLIER_SETTING,
            target_id=str(setting.pk),
            before=before,
            after=setting,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_quota(cls, *, quota, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or quota.tenant,
            target_type=cls.TARGET_SUPPLIER_QUOTA,
            target_id=str(quota.pk),
            before=before,
            after=quota,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="supplier.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )