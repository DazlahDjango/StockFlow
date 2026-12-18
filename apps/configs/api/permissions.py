from __future__ import annotations

from typing import Any

from rest_framework.permissions import BasePermission

from apps.configs.access.assertions import is_platform_superadmin


class IsPlatformSuperadmin(BasePermission):
    message = "Platform superadmin privileges are required."

    def has_permission(self, request: Any, view: Any) -> bool:
        return is_platform_superadmin(getattr(request, "user", None))


class IsPlatformSuperadminOrSystem(BasePermission):
    message = "Platform superadmin or system actor privileges are required."

    def has_permission(self, request: Any, view: Any) -> bool:
        actor = getattr(request, "configs_actor", None)
        if actor is not None and getattr(actor, "is_system", False):
            return True
        return is_platform_superadmin(getattr(request, "user", None))


class IsAuthenticatedPlatformUser(BasePermission):
    message = "Authentication is required."

    def has_permission(self, request: Any, view: Any) -> bool:
        user = getattr(request, "user", None)
        return user is not None and bool(getattr(user, "is_authenticated", False))


class IsPublicHealthEndpoint(BasePermission):
    message = "Public health endpoint."

    def has_permission(self, request: Any, view: Any) -> bool:
        return True


PLATFORM_PERMISSION_CLASSES = [IsAuthenticatedPlatformUser, IsPlatformSuperadmin]
PUBLIC_HEALTH_PERMISSION_CLASSES = [IsPublicHealthEndpoint]