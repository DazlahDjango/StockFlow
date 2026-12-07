# apps/suppliers/managers/__init__.py

from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.managers.supplier import SupplierManager as SupplierModelManager
from apps.suppliers.managers.supplier_contact import SupplierContactManager
from apps.suppliers.managers.supplier_address import SupplierAddressManager
from apps.suppliers.managers.supplier_document import SupplierDocumentManager
from apps.suppliers.managers.supplier_category import SupplierCategoryManager
from apps.suppliers.managers.supplier_bank_account import SupplierBankAccountManager
from apps.suppliers.managers.supplier_note import SupplierNoteManager
from apps.suppliers.managers.supplier_setting import SupplierSettingManager
from apps.suppliers.managers.supplier_quota import SupplierQuotaManager

__all__ = [
    "SupplierManager",
    "SupplierModelManager",
    "SupplierContactManager",
    "SupplierAddressManager",
    "SupplierDocumentManager",
    "SupplierCategoryManager",
    "SupplierBankAccountManager",
    "SupplierNoteManager",
    "SupplierSettingManager",
    "SupplierQuotaManager",
]