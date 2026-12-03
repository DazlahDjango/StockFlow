# apps/catalog/api/permissions/base.py

from rest_framework.permissions import BasePermission as DRFBasePermission
from rest_framework.permissions import IsAuthenticated as DRFIsAuthenticated
from rest_framework.permissions import IsAuthenticatedOrReadOnly as DRFIsAuthenticatedOrReadOnly

from apps.accounts.access.actor import ActorResolver

__all__ = ["CatalogBasePermission", "CatalogIsAuthenticated", "CatalogIsAuthenticatedOrReadOnly"]


class CatalogBasePermission(DRFBasePermission):
    message = "You do not have permission to perform this action."
    code = "catalog_permission_denied"

    def resolve_actor(self, request):
        from apps.catalog.access.actor import resolve_catalog_actor
        return resolve_catalog_actor(request)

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


class CatalogIsAuthenticated(DRFIsAuthenticated):
    code = "not_authenticated"
    message = "Authentication required."


class CatalogIsAuthenticatedOrReadOnly(DRFIsAuthenticatedOrReadOnly):
    code = "not_authenticated"
    message = "Authentication required."