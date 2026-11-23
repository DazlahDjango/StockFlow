from apps.accounts.api.permissions.base import BaseAPIPermission


class MFANotPending(BaseAPIPermission):
    code = "mfa_required"
    message = "Multi-factor authentication must be completed before accessing this resource."

    def has_permission(self, request, view):
        method = getattr(request, "auth_method", "")
        return method != "mfa_pending"


class MFARequiredForAction(BaseAPIPermission):
    code = "mfa_enrollment_required"
    message = "MFA must be enabled on your account for this action."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_superuser or actor.is_platform_admin:
            return True
        user = getattr(request, "user", None)
        if user is None:
            return False
        return bool(getattr(user, "is_mfa_enabled", False))