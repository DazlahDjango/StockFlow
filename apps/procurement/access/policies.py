from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "PROCUREMENT_POLICIES", "register_procurement_policies"]


PROCUREMENT_POLICIES = (
    Policy(code="procurement.request.view", description="View purchase requests", required_permissions=frozenset({"procurement.request.view"})),
    Policy(code="procurement.request.create", description="Create a purchase request", required_permissions=frozenset({"procurement.request.create"})),
    Policy(code="procurement.request.edit", description="Edit a purchase request", required_permissions=frozenset({"procurement.request.edit"})),
    Policy(code="procurement.request.submit", description="Submit a purchase request for approval", required_permissions=frozenset({"procurement.request.submit"})),
    Policy(code="procurement.request.cancel", description="Cancel a purchase request", required_permissions=frozenset({"procurement.request.cancel"})),
    Policy(code="procurement.request.approve", description="Approve or reject a purchase request", required_permissions=frozenset({"procurement.request.approve"}), requires_admin=False),
    Policy(code="procurement.request.convert", description="Convert an approved purchase request into a purchase order", required_permissions=frozenset({"procurement.request.convert"}), requires_admin=False),
    Policy(code="procurement.order.view", description="View purchase orders", required_permissions=frozenset({"procurement.order.view"})),
    Policy(code="procurement.order.create", description="Create a purchase order", required_permissions=frozenset({"procurement.order.create"})),
    Policy(code="procurement.order.edit", description="Edit a purchase order", required_permissions=frozenset({"procurement.order.edit"})),
    Policy(code="procurement.order.submit", description="Submit a purchase order for approval", required_permissions=frozenset({"procurement.order.submit"})),
    Policy(code="procurement.order.approve", description="Approve a purchase order", required_permissions=frozenset({"procurement.order.approve"}), requires_admin=False),
    Policy(code="procurement.order.reject", description="Reject a purchase order", required_permissions=frozenset({"procurement.order.reject"}), requires_admin=False),
    Policy(code="procurement.order.cancel", description="Cancel a purchase order", required_permissions=frozenset({"procurement.order.cancel"})),
    Policy(code="procurement.order.close", description="Close a purchase order", required_permissions=frozenset({"procurement.order.close"}), requires_admin=False),
    Policy(code="procurement.order.export", description="Export purchase orders", required_permissions=frozenset({"procurement.order.export"}), requires_admin=True),
    Policy(code="procurement.receipt.view", description="View goods receipts", required_permissions=frozenset({"procurement.receipt.view"})),
    Policy(code="procurement.receipt.create", description="Create a goods receipt", required_permissions=frozenset({"procurement.receipt.create"})),
    Policy(code="procurement.receipt.edit", description="Edit a goods receipt", required_permissions=frozenset({"procurement.receipt.edit"})),
    Policy(code="procurement.receipt.post", description="Post a goods receipt to inventory", required_permissions=frozenset({"procurement.receipt.post"})),
    Policy(code="procurement.receipt.cancel", description="Cancel a goods receipt", required_permissions=frozenset({"procurement.receipt.cancel"})),
    Policy(code="procurement.receipt.reverse", description="Reverse a posted goods receipt", required_permissions=frozenset({"procurement.receipt.reverse"}), requires_admin=True),
    Policy(code="procurement.approval.view", description="View approval records and queues", required_permissions=frozenset({"procurement.approval.view"})),
    Policy(code="procurement.approval.act", description="Act on approval records", required_permissions=frozenset({"procurement.approval.act"})),
    Policy(code="procurement.approval.configure", description="Configure approval policies", required_permissions=frozenset({"procurement.approval.configure"}), requires_admin=True),
    Policy(code="procurement.sequence.view", description="View procurement sequences", required_permissions=frozenset({"procurement.sequence.view"})),
    Policy(code="procurement.sequence.configure", description="Configure procurement sequences", required_permissions=frozenset({"procurement.sequence.configure"}), requires_admin=True),
    Policy(code="procurement.settings.view", description="View procurement settings", required_permissions=frozenset({"procurement.settings.view"})),
    Policy(code="procurement.settings.configure", description="Configure procurement settings", required_permissions=frozenset({"procurement.settings.configure"}), requires_admin=True),
)


def register_procurement_policies():
    for policy in PROCUREMENT_POLICIES:
        PolicyRegistry.register(policy)