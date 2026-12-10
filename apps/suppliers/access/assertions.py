# apps/suppliers/access/assertions.py

from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.suppliers.exceptions import SupplierPermissionDenied

__all__ = ["SupplierAssertions"]


class SupplierAssertions:
    @staticmethod
    def assert_tenant(actor, tenant_id):
        AccountAssertions.assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_supplier_in_tenant(actor, supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        AccountAssertions.assert_same_tenant(actor, supplier.tenant_id)
        return actor

    @staticmethod
    def assert_contact_in_tenant(actor, contact):
        if contact is None:
            raise SupplierPermissionDenied("Supplier contact is required.")
        AccountAssertions.assert_same_tenant(actor, contact.tenant_id)
        return actor

    @staticmethod
    def assert_address_in_tenant(actor, address):
        if address is None:
            raise SupplierPermissionDenied("Supplier address is required.")
        AccountAssertions.assert_same_tenant(actor, address.tenant_id)
        return actor

    @staticmethod
    def assert_document_in_tenant(actor, document):
        if document is None:
            raise SupplierPermissionDenied("Supplier document is required.")
        AccountAssertions.assert_same_tenant(actor, document.tenant_id)
        return actor

    @staticmethod
    def assert_category_in_tenant(actor, category):
        if category is None:
            raise SupplierPermissionDenied("Supplier category is required.")
        AccountAssertions.assert_same_tenant(actor, category.tenant_id)
        return actor

    @staticmethod
    def assert_bank_account_in_tenant(actor, bank_account):
        if bank_account is None:
            raise SupplierPermissionDenied("Supplier bank account is required.")
        AccountAssertions.assert_same_tenant(actor, bank_account.tenant_id)
        return actor

    @staticmethod
    def assert_note_in_tenant(actor, note):
        if note is None:
            raise SupplierPermissionDenied("Supplier note is required.")
        AccountAssertions.assert_same_tenant(actor, note.tenant_id)
        return actor

    @staticmethod
    def assert_contact_belongs_to_supplier(contact, supplier):
        if contact is None:
            raise SupplierPermissionDenied("Supplier contact is required.")
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if contact.supplier_id != supplier.pk:
            raise SupplierPermissionDenied("Contact does not belong to the target supplier.")

    @staticmethod
    def assert_address_belongs_to_supplier(address, supplier):
        if address is None:
            raise SupplierPermissionDenied("Supplier address is required.")
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if address.supplier_id != supplier.pk:
            raise SupplierPermissionDenied("Address does not belong to the target supplier.")

    @staticmethod
    def assert_document_belongs_to_supplier(document, supplier):
        if document is None:
            raise SupplierPermissionDenied("Supplier document is required.")
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if document.supplier_id != supplier.pk:
            raise SupplierPermissionDenied("Document does not belong to the target supplier.")

    @staticmethod
    def assert_bank_account_belongs_to_supplier(bank_account, supplier):
        if bank_account is None:
            raise SupplierPermissionDenied("Supplier bank account is required.")
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if bank_account.supplier_id != supplier.pk:
            raise SupplierPermissionDenied("Bank account does not belong to the target supplier.")

    @staticmethod
    def assert_note_belongs_to_supplier(note, supplier):
        if note is None:
            raise SupplierPermissionDenied("Supplier note is required.")
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if note.supplier_id != supplier.pk:
            raise SupplierPermissionDenied("Note does not belong to the target supplier.")

    @staticmethod
    def assert_supplier_mutable(supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        from apps.suppliers.constants import SupplierStatus
        from apps.suppliers.exceptions import SupplierArchivedError, SupplierDeletedError, SupplierPermissionDenied as _Denied
        if supplier.status == SupplierStatus.ARCHIVED:
            raise SupplierArchivedError(details={"supplier_id": str(supplier.pk)})
        if supplier.is_deleted:
            raise SupplierDeletedError(details={"supplier_id": str(supplier.pk)})
        return True

    @staticmethod
    def assert_supplier_active(supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if not supplier.is_active:
            raise SupplierPermissionDenied("Supplier is not active.")

    @staticmethod
    def assert_supplier_purchasable(supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if not supplier.is_purchasable:
            raise SupplierPermissionDenied("Supplier cannot be used for procurement in its current state.")

    @staticmethod
    def assert_supplier_not_blocked(supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if supplier.is_blocked:
            raise SupplierPermissionDenied("Supplier is blocked.")

    @staticmethod
    def assert_supplier_not_deleted(supplier):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        if supplier.is_deleted:
            raise SupplierPermissionDenied("Supplier is deleted.")

    @staticmethod
    def assert_status_transition(supplier, target_status):
        if supplier is None:
            raise SupplierPermissionDenied("Supplier is required.")
        from apps.suppliers.constants import SUPPLIER_STATUS_TRANSITIONS
        allowed = SUPPLIER_STATUS_TRANSITIONS.get(supplier.status, frozenset())
        if target_status not in allowed:
            raise SupplierPermissionDenied(f"Supplier cannot transition from {supplier.status} to {target_status}.")

    @staticmethod
    def assert_document_status_transition(document, target_status):
        if document is None:
            raise SupplierPermissionDenied("Supplier document is required.")
        from apps.suppliers.constants import SUPPLIER_DOCUMENT_STATUS_TRANSITIONS
        allowed = SUPPLIER_DOCUMENT_STATUS_TRANSITIONS.get(document.status, frozenset())
        if target_status not in allowed:
            raise SupplierPermissionDenied(f"Document cannot transition from {document.status} to {target_status}.")

    @staticmethod
    def assert_quota_available(tenant, key, increment=1):
        from apps.suppliers.models import SupplierQuota
        if not SupplierQuota.objects.has_capacity(tenant, key, increment=increment):
            raise SupplierPermissionDenied(f"Supplier quota '{key}' has been exceeded.")

    @staticmethod
    def assert_bank_account_sensitive_access(actor):
        if actor is None:
            raise SupplierPermissionDenied("Actor is required.")
        permission_codes = getattr(actor, "permission_codes", frozenset())
        if "supplier.bank_account.view_sensitive" not in permission_codes and not actor.is_tenant_owner and not actor.is_tenant_admin:
            raise SupplierPermissionDenied("Actor cannot view sensitive bank account data.")

    @staticmethod
    def assert_supplier_export_allowed(actor):
        if actor is None:
            raise SupplierPermissionDenied("Actor is required.")
        permission_codes = getattr(actor, "permission_codes", frozenset())
        if "supplier.export" not in permission_codes and not actor.is_tenant_owner and not actor.is_tenant_admin:
            raise SupplierPermissionDenied("Actor cannot export supplier data.")

    @staticmethod
    def assert_supplier_import_allowed(actor):
        if actor is None:
            raise SupplierPermissionDenied("Actor is required.")
        permission_codes = getattr(actor, "permission_codes", frozenset())
        if "supplier.import" not in permission_codes and not actor.is_tenant_owner and not actor.is_tenant_admin:
            raise SupplierPermissionDenied("Actor cannot import supplier data.")