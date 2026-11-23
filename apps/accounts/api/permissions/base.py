from rest_framework.permissions import BasePermission as DRFBasePermission
from rest_framework.permissions import IsAuthenticated as DRFIsAuthenticated
from rest_framework.permissions import IsAuthenticatedOrReadOnly as DRFIsAuthenticatedOrReadOnly

from apps.accounts.access.actor import ActorResolver


class BaseAPIPermission(DRFBasePermission):
    message = "You do not have permission to perform this action."
    code = "permission_denied"

    def __init__(self, code=None, message=None):
        if code is not None:
            self.code = code
        if message is not None:
            self.message = message

    def resolve_actor(self, request):
        actor = ActorResolver.resolve(request)
        return actor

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


class IsAuthenticated(DRFIsAuthenticated):
    code = "not_authenticated"
    message = "Authentication required."


class IsAuthenticatedOrReadOnly(DRFIsAuthenticatedOrReadOnly):
    code = "not_authenticated"
    message = "Authentication required."


class IsSuperuser(BaseAPIPermission):
    code = "not_superuser"
    message = "Superuser privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        return bool(actor and actor.is_superuser)


class IsPlatformAdmin(BaseAPIPermission):
    code = "not_platform_admin"
    message = "Platform administrator privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None:
            return False
        return bool(actor.is_platform_admin or actor.is_superuser)