# apps/suppliers/services/contact/__init__.py

from apps.suppliers.services.contact.query import (
    get_contact,
    get_primary_contact,
    list_contacts,
    list_primary_contacts,
    search_contacts,
)
from apps.suppliers.services.contact.validate import (
    ensure_contact_email_unique,
    validate_contact_payload,
    validate_primary_contact_transition,
    validate_supplier_contact_quota,
)
from apps.suppliers.services.contact.write import (
    create_contact,
    delete_contact,
    mark_contact_notify,
    restore_contact,
    set_primary_contact,
    unset_primary_contact,
    update_contact,
)

__all__ = [
    "get_contact",
    "get_primary_contact",
    "list_contacts",
    "list_primary_contacts",
    "search_contacts",
    "ensure_contact_email_unique",
    "validate_contact_payload",
    "validate_primary_contact_transition",
    "validate_supplier_contact_quota",
    "create_contact",
    "delete_contact",
    "mark_contact_notify",
    "restore_contact",
    "set_primary_contact",
    "unset_primary_contact",
    "update_contact",
]