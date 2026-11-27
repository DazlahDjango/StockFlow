from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "INVENTORY_POLICIES", "register_inventory_policies"]


INVENTORY_POLICIES = (
    Policy(code="inventory.stock_movement.view", description="View stock movements", required_permissions=frozenset({"inventory.stock_movement.view"})),
    Policy(code="inventory.stock_movement.post", description="Post a stock movement", required_permissions=frozenset({"inventory.stock_movement.post"})),
    Policy(code="inventory.stock_balance.view", description="View stock balances", required_permissions=frozenset({"inventory.stock_balance.view"})),
    Policy(code="inventory.stock_reservation.view", description="View stock reservations", required_permissions=frozenset({"inventory.stock_reservation.view"})),
    Policy(code="inventory.stock_reservation.manage", description="Create or release reservations", required_permissions=frozenset({"inventory.stock_reservation.manage"})),
    Policy(code="inventory.transfer.view", description="View stock transfers", required_permissions=frozenset({"inventory.transfer.view"})),
    Policy(code="inventory.transfer.create", description="Create a stock transfer", required_permissions=frozenset({"inventory.transfer.create"})),
    Policy(code="inventory.transfer.approve", description="Approve a stock transfer", required_permissions=frozenset({"inventory.transfer.approve"})),
    Policy(code="inventory.transfer.complete", description="Complete a stock transfer", required_permissions=frozenset({"inventory.transfer.complete"})),
    Policy(code="inventory.transfer.cancel", description="Cancel a stock transfer", required_permissions=frozenset({"inventory.transfer.cancel"})),
    Policy(code="inventory.adjustment.view", description="View stock adjustments", required_permissions=frozenset({"inventory.adjustment.view"})),
    Policy(code="inventory.adjustment.create", description="Create a stock adjustment", required_permissions=frozenset({"inventory.adjustment.create"})),
    Policy(code="inventory.adjustment.approve", description="Approve a stock adjustment", required_permissions=frozenset({"inventory.adjustment.approve"})),
    Policy(code="inventory.adjustment.post", description="Post an approved adjustment", required_permissions=frozenset({"inventory.adjustment.post"}), requires_admin=False),
    Policy(code="inventory.adjustment.reject", description="Reject a stock adjustment", required_permissions=frozenset({"inventory.adjustment.reject"}), requires_admin=False),
    Policy(code="inventory.count.view", description="View stock counts", required_permissions=frozenset({"inventory.count.view"})),
    Policy(code="inventory.count.create", description="Open a stock count", required_permissions=frozenset({"inventory.count.create"})),
    Policy(code="inventory.count.submit", description="Submit stock count lines", required_permissions=frozenset({"inventory.count.submit"})),
    Policy(code="inventory.count.review", description="Review a stock count", required_permissions=frozenset({"inventory.count.review"})),
    Policy(code="inventory.count.post", description="Post a stock count", required_permissions=frozenset({"inventory.count.post"})),
    Policy(code="inventory.count.cancel", description="Cancel a stock count", required_permissions=frozenset({"inventory.count.cancel"})),
    Policy(code="inventory.reason.view", description="View stock movement reasons", required_permissions=frozenset({"inventory.reason.view"})),
    Policy(code="inventory.reason.manage", description="Manage tenant stock movement reasons", required_permissions=frozenset({"inventory.reason.manage"}), requires_admin=True),
    Policy(code="inventory.reconciliation.run", description="Run ledger/balance reconciliation", required_permissions=frozenset({"inventory.reconciliation.run"}), requires_admin=True),
    Policy(code="inventory.export", description="Export inventory data", required_permissions=frozenset({"inventory.export"}), requires_admin=True),
)


def register_inventory_policies():
    for policy in INVENTORY_POLICIES:
        PolicyRegistry.register(policy)