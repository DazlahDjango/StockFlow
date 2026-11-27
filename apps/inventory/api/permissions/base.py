from rest_framework.permissions import BasePermission as DRFBasePermission
from rest_framework.permissions import IsAuthenticated as DRFIsAuthenticated
from rest_framework.permissions import IsAuthenticatedOrReadOnly as DRFIsAuthenticatedOrReadOnly

from apps.accounts.access.actor import ActorResolver

__all__ = ["InventoryBasePermission", "InventoryIsAuthenticated", "InventoryIsAuthenticatedOrReadOnly"]


class InventoryBasePermission(DRFBasePermission):
    message = "You do not have permission to perform this action."
    code = "inventory_permission_denied"

    def resolve_actor(self, request):
        return ActorResolver.resolve(request)

    def deny(self, code=None, message=None):
        if code is not None:
            self.code = code
        if message is not None:
            self.message = message
        return False

    def has_permission(self, request, view):
        return True

    def has_object_permission(self, request, view, obj):
        return True


class InventoryIsAuthenticated(DRFIsAuthenticated):
    code = "not_authenticated"
    message = "Authentication required."


class InventoryIsAuthenticatedOrReadOnly(DRFIsAuthenticatedOrReadOnly):
    code = "not_authenticated"
    message = "Authentication required."