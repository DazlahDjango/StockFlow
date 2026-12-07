from apps.accounts.api.permissions.base import BaseAPIPermission
from apps.accounts.access.actor import ActorResolver

__all__ = ["ProcurementBasePermission", "ProcurementPermissionDenied"]


class ProcurementPermissionDenied(Exception):
    pass


class ProcurementBasePermission(BaseAPIPermission):
    message = "You do not have permission to perform this procurement action."
    code = "procurement_permission_denied"
    required_permission = None
    required_permissions = frozenset()

    def resolve_actor(self, request):
        from apps.procurement.access.actor import resolve_procurement_actor
        try:
            actor = resolve_procurement_actor(request)
        except Exception:
            actor = None
        if actor is None:
            actor = ActorResolver.resolve(request)
        return actor

    def get_required_permissions(self):
        if self.required_permission:
            return frozenset({self.required_permission})
        return frozenset(self.required_permissions)

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not getattr(actor, "is_authenticated", False) or not getattr(actor, "user_id", None):
            return self.deny(code="not_authenticated", message="Authentication required.")
        required = self.get_required_permissions()
        if not required:
            return True
        granted = getattr(actor, "permission_codes", frozenset())
        if getattr(actor, "is_tenant_owner", False) or getattr(actor, "is_tenant_admin", False):
            return True
        if not required.issubset(granted):
            return self.deny(code=self.code, message=self.message)
        return True