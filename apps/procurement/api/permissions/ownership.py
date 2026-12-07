from apps.procurement.api.permissions.base import ProcurementBasePermission

__all__ = ["IsPurchaseRequestRequester", "IsPurchaseOrderOwner"]


class IsPurchaseRequestRequester(ProcurementBasePermission):
    code = "not_request_requester"
    message = "You are not the requester of this purchase request."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not getattr(actor, "user_id", None):
            return self.deny(code="not_authenticated", message="Authentication required.")
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_tenant_owner", False):
            return True
        requested_by_id = getattr(obj, "requested_by_id", None)
        if requested_by_id is None:
            return True
        return str(requested_by_id) == str(actor.user_id) or self.deny()


class IsPurchaseOrderOwner(ProcurementBasePermission):
    code = "not_order_owner"
    message = "You are not the requester of this purchase order."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not getattr(actor, "user_id", None):
            return self.deny(code="not_authenticated", message="Authentication required.")
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_tenant_owner", False):
            return True
        requested_by_id = getattr(obj, "requested_by_id", None)
        if requested_by_id is None:
            return True
        return str(requested_by_id) == str(actor.user_id) or self.deny()