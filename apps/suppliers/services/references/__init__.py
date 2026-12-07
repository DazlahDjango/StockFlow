# apps/suppliers/services/references/__init__.py

from apps.suppliers.services.references.inventory import (
    supplier_capabilities_for_inventory,
    supplier_contact_for_inventory,
    supplier_for_inventory,
)
from apps.suppliers.services.references.procurement import (
    assert_supplier_usable_for_procurement,
    get_supplier_for_procurement,
    list_suppliers_for_procurement,
)
from apps.suppliers.services.references.reporting import (
    supplier_metrics,
    suppliers_for_reporting,
)

__all__ = [
    "supplier_capabilities_for_inventory",
    "supplier_contact_for_inventory",
    "supplier_for_inventory",
    "assert_supplier_usable_for_procurement",
    "get_supplier_for_procurement",
    "list_suppliers_for_procurement",
    "supplier_metrics",
    "suppliers_for_reporting",
]