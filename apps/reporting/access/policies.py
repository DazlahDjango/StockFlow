# apps/reporting/access/policies.py
from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "REPORTING_POLICIES", "register_reporting_policies"]


REPORTING_POLICIES = (
    Policy(code="reporting.dashboard.view", description="View the reporting dashboard", required_permissions=frozenset({"reporting.dashboard.view"})),
    Policy(code="reporting.dashboard.export", description="Export the reporting dashboard", required_permissions=frozenset({"reporting.dashboard.export"})),
    Policy(code="reporting.kpi.view", description="View KPI reports", required_permissions=frozenset({"reporting.kpi.view"})),
    Policy(code="reporting.inventory.view", description="View inventory reports", required_permissions=frozenset({"reporting.inventory.view"})),
    Policy(code="reporting.stock.view", description="View stock reports", required_permissions=frozenset({"reporting.stock.view"})),
    Policy(code="reporting.procurement.view", description="View procurement reports", required_permissions=frozenset({"reporting.procurement.view"})),
    Policy(code="reporting.sales.view", description="View sales reports", required_permissions=frozenset({"reporting.sales.view"})),
    Policy(code="reporting.suppliers.view", description="View supplier reports", required_permissions=frozenset({"reporting.suppliers.view"})),
    Policy(code="reporting.warehouse.view", description="View warehouse reports", required_permissions=frozenset({"reporting.warehouse.view"})),
    Policy(code="reporting.activity.view", description="View the activity feed", required_permissions=frozenset({"reporting.activity.view"})),
    Policy(code="reporting.movement.view", description="View movement history reports", required_permissions=frozenset({"reporting.movement.view"})),
    Policy(code="reporting.saved_report.view", description="View saved report definitions", required_permissions=frozenset({"reporting.saved_report.view"})),
    Policy(code="reporting.saved_report.create", description="Create a saved report definition", required_permissions=frozenset({"reporting.saved_report.create"})),
    Policy(code="reporting.saved_report.update", description="Update a saved report definition", required_permissions=frozenset({"reporting.saved_report.update"}), requires_owner=True),
    Policy(code="reporting.saved_report.delete", description="Delete a saved report definition", required_permissions=frozenset({"reporting.saved_report.delete"}), requires_owner=True),
    Policy(code="reporting.saved_report.share", description="Share a saved report definition with the tenant", required_permissions=frozenset({"reporting.saved_report.share"}), requires_admin=True),
    Policy(code="reporting.export.create", description="Create a report export job", required_permissions=frozenset({"reporting.export.create"})),
    Policy(code="reporting.export.view", description="View report export jobs", required_permissions=frozenset({"reporting.export.view"})),
    Policy(code="reporting.export.download", description="Download a completed report export", required_permissions=frozenset({"reporting.export.download"})),
    Policy(code="reporting.export.cancel", description="Cancel a pending report export", required_permissions=frozenset({"reporting.export.cancel"}), requires_owner=True),
    Policy(code="reporting.export.delete", description="Delete a report export job", required_permissions=frozenset({"reporting.export.delete"}), requires_admin=True),
    Policy(code="reporting.snapshot.view", description="View snapshot projections", required_permissions=frozenset({"reporting.snapshot.view"})),
    Policy(code="reporting.snapshot.rebuild", description="Rebuild snapshot projections", required_permissions=frozenset({"reporting.snapshot.rebuild"}), requires_admin=True),
    Policy(code="reporting.snapshot.reconcile", description="Reconcile snapshots against ledger", required_permissions=frozenset({"reporting.snapshot.reconcile"}), requires_admin=True),
    Policy(code="reporting.aggregate.view", description="View aggregate projections", required_permissions=frozenset({"reporting.aggregate.view"})),
    Policy(code="reporting.aggregate.rebuild", description="Rebuild aggregate projections", required_permissions=frozenset({"reporting.aggregate.rebuild"}), requires_admin=True),
    Policy(code="reporting.activity.rebuild", description="Rebuild the activity feed projection", required_permissions=frozenset({"reporting.activity.rebuild"}), requires_admin=True),
    Policy(code="reporting.activity.mark_read", description="Mark activity entries as read", required_permissions=frozenset({"reporting.activity.mark_read"})),
    Policy(code="reporting.admin.configure", description="Configure reporting settings and quotas", required_permissions=frozenset({"reporting.admin.configure"}), requires_admin=True),
)


def register_reporting_policies():
    for policy in REPORTING_POLICIES:
        PolicyRegistry.register(policy)