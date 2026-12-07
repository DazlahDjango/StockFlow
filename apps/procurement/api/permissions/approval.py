from apps.procurement.api.permissions.base import ProcurementBasePermission

__all__ = [
    "CanViewApproval",
    "CanActOnApproval",
    "CanConfigureApprovalPolicy",
]


class CanViewApproval(ProcurementBasePermission):
    required_permission = "procurement.approval.view"
    code = "cannot_view_approval"
    message = "You do not have permission to view approvals."


class CanActOnApproval(ProcurementBasePermission):
    required_permission = "procurement.approval.act"
    code = "cannot_act_on_approval"
    message = "You do not have permission to act on approvals."


class CanConfigureApprovalPolicy(ProcurementBasePermission):
    required_permission = "procurement.approval.configure"
    code = "cannot_configure_approval_policy"
    message = "You do not have permission to configure approval policies."