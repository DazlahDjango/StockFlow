from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "WAREHOUSE_POLICIES", "register_warehouse_policies"]


WAREHOUSE_POLICIES = (
    Policy(code="warehouse.warehouse.view", description="View warehouses", required_permissions=frozenset({"warehouse.warehouse.view"})),
    Policy(code="warehouse.warehouse.create", description="Create a warehouse", required_permissions=frozenset({"warehouse.warehouse.create"}), requires_admin=True),
    Policy(code="warehouse.warehouse.update", description="Update warehouse details", required_permissions=frozenset({"warehouse.warehouse.update"})),
    Policy(code="warehouse.warehouse.activate", description="Activate a warehouse", required_permissions=frozenset({"warehouse.warehouse.activate"}), requires_admin=True),
    Policy(code="warehouse.warehouse.suspend", description="Suspend a warehouse", required_permissions=frozenset({"warehouse.warehouse.suspend"}), requires_admin=True),
    Policy(code="warehouse.warehouse.archive", description="Archive a warehouse", required_permissions=frozenset({"warehouse.warehouse.archive"}), requires_admin=True),
    Policy(code="warehouse.warehouse.restore", description="Restore a deleted warehouse", required_permissions=frozenset({"warehouse.warehouse.restore"}), requires_admin=True),
    Policy(code="warehouse.warehouse.delete", description="Soft-delete a warehouse", required_permissions=frozenset({"warehouse.warehouse.delete"}), requires_admin=True),
    Policy(code="warehouse.warehouse.set_default", description="Set the default warehouse for a tenant", required_permissions=frozenset({"warehouse.warehouse.set_default"}), requires_admin=True),
    Policy(code="warehouse.settings.view", description="View warehouse settings", required_permissions=frozenset({"warehouse.settings.view"})),
    Policy(code="warehouse.settings.manage", description="Manage warehouse settings", required_permissions=frozenset({"warehouse.settings.manage"}), requires_admin=True),
    Policy(code="warehouse.location.view", description="View warehouse locations", required_permissions=frozenset({"warehouse.location.view"})),
    Policy(code="warehouse.location.create", description="Create a location", required_permissions=frozenset({"warehouse.location.create"})),
    Policy(code="warehouse.location.update", description="Update a location", required_permissions=frozenset({"warehouse.location.update"})),
    Policy(code="warehouse.location.move", description="Move a location within the hierarchy", required_permissions=frozenset({"warehouse.location.move"}), requires_admin=True),
    Policy(code="warehouse.location.archive", description="Archive a location", required_permissions=frozenset({"warehouse.location.archive"})),
    Policy(code="warehouse.location.delete", description="Soft-delete a location", required_permissions=frozenset({"warehouse.location.delete"}), requires_admin=True),
    Policy(code="warehouse.location.set_default", description="Set a default location of a given type", required_permissions=frozenset({"warehouse.location.set_default"}), requires_admin=True),
    Policy(code="warehouse.assignment.view", description="View warehouse assignments", required_permissions=frozenset({"warehouse.assignment.view"})),
    Policy(code="warehouse.assignment.assign", description="Assign a user to a warehouse", required_permissions=frozenset({"warehouse.assignment.assign"}), requires_admin=True),
    Policy(code="warehouse.assignment.revoke", description="Revoke a warehouse assignment", required_permissions=frozenset({"warehouse.assignment.revoke"}), requires_admin=True),
    Policy(code="warehouse.assignment.set_primary", description="Set a primary warehouse assignment", required_permissions=frozenset({"warehouse.assignment.set_primary"}), requires_admin=False),
    Policy(code="warehouse.capacity.view", description="View warehouse and location capacity", required_permissions=frozenset({"warehouse.capacity.view"})),
    Policy(code="warehouse.capacity.manage", description="Manage capacity limits", required_permissions=frozenset({"warehouse.capacity.manage"}), requires_admin=True),
    Policy(code="warehouse.export", description="Export warehouse data", required_permissions=frozenset({"warehouse.export"}), requires_admin=True),
)


def register_warehouse_policies():
    for policy in WAREHOUSE_POLICIES:
        PolicyRegistry.register(policy)