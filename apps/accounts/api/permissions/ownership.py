from apps.accounts.api.permissions.base import BaseAPIPermission


class IsSelf(BaseAPIPermission):
    code = "not_self"
    message = "You may only access your own account."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        target_user_id = self._target_user_id(request, view)
        if target_user_id is None:
            return True
        return str(actor.user_id) == str(target_user_id)

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "id", None)
        if owner_id is None:
            return False
        return str(actor.user_id) == str(owner_id)

    def _target_user_id(self, request, view):
        kwargs = getattr(view, "kwargs", {}) or {}
        for key in ("user_id", "user_pk", "pk"):
            if key in kwargs:
                return kwargs[key]
        return None


class IsSelfOrAdmin(BaseAPIPermission):
    code = "not_self_or_admin"
    message = "You may only access your own account or must be an administrator."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_platform_admin or actor.is_superuser:
            return True
        target_user_id = self._target_user_id(request, view)
        if target_user_id is None:
            return True
        return str(actor.user_id) == str(target_user_id)

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_platform_admin or actor.is_superuser:
            return True
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "id", None)
        if owner_id is None:
            return False
        return str(actor.user_id) == str(owner_id)

    def _target_user_id(self, request, view):
        kwargs = getattr(view, "kwargs", {}) or {}
        for key in ("user_id", "user_pk", "pk"):
            if key in kwargs:
                return kwargs[key]
        return None


class IsOwnerOrAdmin(BaseAPIPermission):
    code = "not_owner_or_admin"
    message = "You must own this resource or be an administrator."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_platform_admin or actor.is_superuser:
            return True
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "owner_id", None)
        if owner_id is None:
            return False
        return str(actor.user_id) == str(owner_id)