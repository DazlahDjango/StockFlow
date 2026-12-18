from __future__ import annotations

from typing import Any

from rest_framework.permissions import BasePermission

from apps.configs.access.assertions import assert_platform_context, assert_platform_superadmin, is_platform_superadmin


class IsPlatformSuperAdmin(BasePermission):
    message = "Platform superadmin privileges are required."

    def has_permission(self, request: Any, view: Any) -> bool:
        user = getattr(request, "user", None)
        if not is_platform_superadmin(user):
            return False
        return bool(getattr(request, "platform_admin", True))


class IsPlatformSuperAdminOrSystem(BasePermission):
    message = "Platform superadmin or system actor privileges are required."

    def has_permission(self, request: Any, view: Any) -> bool:
        actor = getattr(request, "configs_actor", None)
        if actor is not None and getattr(actor, "is_system", False):
            return True
        user = getattr(request, "user", None)
        return is_platform_superadmin(user)


class IsPlatformAdminContext(BasePermission):
    message = "Platform admin context is required."

    def has_permission(self, request: Any, view: Any) -> bool:
        try:
            assert_platform_context(request)
        except Exception:
            return False
        return True


class IsAuthenticatedPlatformUser(BasePermission):
    message = "Authentication is required."

    def has_permission(self, request: Any, view: Any) -> bool:
        user = getattr(request, "user", None)
        return user is not None and bool(getattr(user, "is_authenticated", False))


class DenyAll(BasePermission):
    message = "Access denied."

    def has_permission(self, request: Any, view: Any) -> bool:
        return False


def platform_permission_classes() -> list[type[BasePermission]]:
    return [IsAuthenticatedPlatformUser, IsPlatformSuperAdmin]


def enforce_platform_superadmin(request: Any) -> None:
    assert_platform_superadmin(getattr(request, "user", None))