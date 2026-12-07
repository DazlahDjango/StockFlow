# apps/suppliers/access/policies.py

from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "SUPPLIER_POLICIES", "register_supplier_policies"]


SUPPLIER_POLICIES = (
    Policy(code="supplier.supplier.view", description="View suppliers", required_permissions=frozenset({"supplier.supplier.view"})),
    Policy(code="supplier.supplier.create", description="Create a supplier", required_permissions=frozenset({"supplier.supplier.create"}), requires_admin=False),
    Policy(code="supplier.supplier.update", description="Update supplier details", required_permissions=frozenset({"supplier.supplier.update"}), requires_admin=False),
    Policy(code="supplier.supplier.activate", description="Activate a supplier", required_permissions=frozenset({"supplier.supplier.activate"}), requires_admin=True),
    Policy(code="supplier.supplier.deactivate", description="Deactivate a supplier", required_permissions=frozenset({"supplier.supplier.deactivate"}), requires_admin=True),
    Policy(code="supplier.supplier.block", description="Block a supplier", required_permissions=frozenset({"supplier.supplier.block"}), requires_admin=True),
    Policy(code="supplier.supplier.unblock", description="Unblock a supplier", required_permissions=frozenset({"supplier.supplier.unblock"}), requires_admin=True),
    Policy(code="supplier.supplier.archive", description="Archive a supplier", required_permissions=frozenset({"supplier.supplier.archive"}), requires_admin=True),
    Policy(code="supplier.supplier.restore", description="Restore an archived supplier", required_permissions=frozenset({"supplier.supplier.restore"}), requires_admin=True),
    Policy(code="supplier.supplier.delete", description="Soft-delete a supplier", required_permissions=frozenset({"supplier.supplier.delete"}), requires_admin=True),
    Policy(code="supplier.supplier.restore_deleted", description="Restore a soft-deleted supplier", required_permissions=frozenset({"supplier.supplier.restore_deleted"}), requires_admin=True),
    Policy(code="supplier.supplier.set_preferred", description="Set or unset a preferred supplier", required_permissions=frozenset({"supplier.supplier.set_preferred"}), requires_admin=True),
    Policy(code="supplier.supplier.export", description="Export supplier data", required_permissions=frozenset({"supplier.export"}), requires_admin=True),
    Policy(code="supplier.supplier.import", description="Import supplier data", required_permissions=frozenset({"supplier.import"}), requires_admin=True),
    Policy(code="supplier.contact.view", description="View supplier contacts", required_permissions=frozenset({"supplier.contact.view"})),
    Policy(code="supplier.contact.create", description="Create a supplier contact", required_permissions=frozenset({"supplier.contact.create"})),
    Policy(code="supplier.contact.update", description="Update a supplier contact", required_permissions=frozenset({"supplier.contact.update"})),
    Policy(code="supplier.contact.delete", description="Delete a supplier contact", required_permissions=frozenset({"supplier.contact.delete"}), requires_admin=True),
    Policy(code="supplier.contact.set_primary", description="Set the primary supplier contact", required_permissions=frozenset({"supplier.contact.set_primary"}), requires_admin=True),
    Policy(code="supplier.address.view", description="View supplier addresses", required_permissions=frozenset({"supplier.address.view"})),
    Policy(code="supplier.address.create", description="Create a supplier address", required_permissions=frozenset({"supplier.address.create"})),
    Policy(code="supplier.address.update", description="Update a supplier address", required_permissions=frozenset({"supplier.address.update"})),
    Policy(code="supplier.address.delete", description="Delete a supplier address", required_permissions=frozenset({"supplier.address.delete"}), requires_admin=True),
    Policy(code="supplier.address.set_default", description="Set the default supplier address per type", required_permissions=frozenset({"supplier.address.set_default"}), requires_admin=True),
    Policy(code="supplier.document.view", description="View supplier documents", required_permissions=frozenset({"supplier.document.view"})),
    Policy(code="supplier.document.upload", description="Upload a supplier document", required_permissions=frozenset({"supplier.document.upload"})),
    Policy(code="supplier.document.replace", description="Replace a supplier document", required_permissions=frozenset({"supplier.document.replace"})),
    Policy(code="supplier.document.download", description="Download a supplier document", required_permissions=frozenset({"supplier.document.download"})),
    Policy(code="supplier.document.approve", description="Approve a supplier document", required_permissions=frozenset({"supplier.document.approve"}), requires_admin=True),
    Policy(code="supplier.document.reject", description="Reject a supplier document", required_permissions=frozenset({"supplier.document.reject"}), requires_admin=True),
    Policy(code="supplier.document.delete", description="Delete a supplier document", required_permissions=frozenset({"supplier.document.delete"}), requires_admin=True),
    Policy(code="supplier.category.view", description="View supplier categories", required_permissions=frozenset({"supplier.category.view"})),
    Policy(code="supplier.category.create", description="Create a supplier category", required_permissions=frozenset({"supplier.category.create"})),
    Policy(code="supplier.category.update", description="Update a supplier category", required_permissions=frozenset({"supplier.category.update"})),
    Policy(code="supplier.category.delete", description="Delete a supplier category", required_permissions=frozenset({"supplier.category.delete"}), requires_admin=True),
    Policy(code="supplier.bank_account.view", description="View supplier bank accounts (masked)", required_permissions=frozenset({"supplier.bank_account.view"})),
    Policy(code="supplier.bank_account.view_sensitive", description="View sensitive supplier bank account data", required_permissions=frozenset({"supplier.bank_account.view_sensitive"}), requires_admin=True),
    Policy(code="supplier.bank_account.create", description="Create a supplier bank account", required_permissions=frozenset({"supplier.bank_account.create"}), requires_admin=True),
    Policy(code="supplier.bank_account.update", description="Update a supplier bank account", required_permissions=frozenset({"supplier.bank_account.update"}), requires_admin=True),
    Policy(code="supplier.bank_account.verify", description="Verify a supplier bank account", required_permissions=frozenset({"supplier.bank_account.verify"}), requires_admin=True),
    Policy(code="supplier.bank_account.delete", description="Delete a supplier bank account", required_permissions=frozenset({"supplier.bank_account.delete"}), requires_admin=True),
    Policy(code="supplier.note.view", description="View supplier notes", required_permissions=frozenset({"supplier.note.view"})),
    Policy(code="supplier.note.view_restricted", description="View restricted supplier notes", required_permissions=frozenset({"supplier.note.view_restricted"}), requires_admin=True),
    Policy(code="supplier.note.view_finance", description="View finance-only supplier notes", required_permissions=frozenset({"supplier.note.view_finance"}), requires_admin=True),
    Policy(code="supplier.note.create", description="Create a supplier note", required_permissions=frozenset({"supplier.note.create"})),
    Policy(code="supplier.note.update", description="Update a supplier note", required_permissions=frozenset({"supplier.note.update"})),
    Policy(code="supplier.note.delete", description="Delete a supplier note", required_permissions=frozenset({"supplier.note.delete"}), requires_admin=True),
    Policy(code="supplier.note.pin", description="Pin or unpin a supplier note", required_permissions=frozenset({"supplier.note.pin"})),
    Policy(code="supplier.setting.view", description="View supplier settings", required_permissions=frozenset({"supplier.setting.view"})),
    Policy(code="supplier.setting.manage", description="Manage supplier settings", required_permissions=frozenset({"supplier.setting.manage"}), requires_admin=True),
    Policy(code="supplier.quota.view", description="View supplier quotas", required_permissions=frozenset({"supplier.quota.view"}), requires_admin=True),
    Policy(code="supplier.quota.manage", description="Manage supplier quotas", required_permissions=frozenset({"supplier.quota.manage"}), requires_admin=True),
    Policy(code="supplier.lookup.view", description="View supplier lookup data", required_permissions=frozenset({"supplier.lookup.view"})),
    Policy(code="supplier.audit.view", description="View supplier audit events", required_permissions=frozenset({"supplier.audit.view"}), requires_admin=True),
)


def register_supplier_policies():
    for policy in SUPPLIER_POLICIES:
        PolicyRegistry.register(policy)