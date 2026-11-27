from apps.accounts.access.assertions import Assertions
from apps.accounts.exceptions import PermissionDeniedError
from apps.inventory.api.permissions.base import InventoryBasePermission

__all__ = ["HasInventoryPolicy", "InventoryPolicyPermissionMixin"]


class HasInventoryPolicy(InventoryBasePermission):
    code = "inventory_policy_denied"
    message = "Inventory policy check failed."
    policy_code = None

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        code = getattr(view, "required_inventory_policy", self.policy_code)
        if not code:
            return True
        try:
            Assertions.assert_policy(actor, code)
        except PermissionDeniedError as exc:
            self.code = getattr(exc, "code", self.code)
            self.message = getattr(exc, "message", self.message)
            return False
        return True


class InventoryPolicyPermissionMixin:
    required_inventory_policy = None

    def check_inventory_policy(self, request, code=None):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            raise PermissionDeniedError(message="Authentication required.")
        Assertions.assert_policy(actor, code or self.required_inventory_policy)
        return actor