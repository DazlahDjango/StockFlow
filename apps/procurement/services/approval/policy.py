from apps.procurement.constants import ApprovalTargetType, ApprovalPolicyScope
from apps.procurement.exceptions import ProcurementApprovalError


_DEFAULT_POLICIES = {
    ApprovalTargetType.PURCHASE_REQUEST: {"required": False, "steps": 1, "scope": ApprovalPolicyScope.TENANT},
    ApprovalTargetType.PURCHASE_ORDER: {"required": True, "steps": 1, "scope": ApprovalPolicyScope.TENANT},
}


def resolve_policy(*, tenant, target_type, scope=None):
    if target_type not in _DEFAULT_POLICIES:
        raise ProcurementApprovalError("Unsupported approval target type.", details={"target_type": target_type})
    policy = dict(_DEFAULT_POLICIES[target_type])
    settings_map = getattr(tenant, "procurement_settings", None)
    if settings_map is not None:
        if target_type == ApprovalTargetType.PURCHASE_REQUEST:
            policy["required"] = bool(getattr(settings_map, "require_request_approval", policy["required"]))
        elif target_type == ApprovalTargetType.PURCHASE_ORDER:
            policy["required"] = bool(getattr(settings_map, "require_order_approval", policy["required"]))
    if scope is not None:
        policy["scope"] = scope
    return policy


def evaluate_policy(*, tenant, target_type, scope=None):
    policy = resolve_policy(tenant=tenant, target_type=target_type, scope=scope)
    return policy