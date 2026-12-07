# apps/suppliers/services/address/__init__.py

from apps.suppliers.services.address.query import (
    get_address,
    get_default_address,
    list_addresses,
    list_default_addresses,
    search_addresses,
)
from apps.suppliers.services.address.validate import (
    validate_address_default_transition,
    validate_address_payload,
    validate_supplier_address_quota,
)
from apps.suppliers.services.address.write import (
    create_address,
    delete_address,
    restore_address,
    set_default_address,
    unset_default_address,
    update_address,
)

__all__ = [
    "get_address",
    "get_default_address",
    "list_addresses",
    "list_default_addresses",
    "search_addresses",
    "validate_address_default_transition",
    "validate_address_payload",
    "validate_supplier_address_quota",
    "create_address",
    "delete_address",
    "restore_address",
    "set_default_address",
    "unset_default_address",
    "update_address",
]