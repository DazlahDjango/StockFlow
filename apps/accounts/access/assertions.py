from apps.accounts.access.policies import PolicyRegistry
from apps.accounts.access.registry import ResourceRegistry, ResourceType
from apps.accounts.exceptions import AuthenticationError, PermissionDeniedError
from apps.accounts.services.authorization.rbac import RBACService


class Assertions:
    @staticmethod
    def assert_authenticated(actor):
        if actor is None or not actor.is_authenticated or not actor.user_id:
            raise AuthenticationError(message="Authentication required.", code="not_authenticated")
        return actor

    @staticmethod
    def assert_same_tenant(actor, tenant_id):
        Assertions.assert_authenticated(actor)
        if actor.is_superuser and actor.is_platform_admin:
            return actor
        if str(actor.tenant_id) != str(tenant_id):
            raise PermissionDeniedError(message="Tenant access denied.", code="tenant_access_denied")
        return actor

    @staticmethod
    def assert_same_actor(actor, user_id):
        Assertions.assert_authenticated(actor)
        if str(actor.user_id) != str(user_id):
            raise PermissionDeniedError(message="You may only perform this action on your own account.")
        return actor

    @staticmethod
    def assert_self_or_admin(actor, user_id):
        Assertions.assert_authenticated(actor)
        if RBACService.is_admin(actor.to_access_context()):
            return actor
        if str(actor.user_id) != str(user_id):
            raise PermissionDeniedError(message="You may only perform this action on your own account.")
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        Assertions.assert_authenticated(actor)
        context = actor.to_access_context()
        if context.is_superuser and context.is_platform_admin:
            return actor
        policy = PolicyRegistry.get(policy_code)
        if policy is None:
            raise PermissionDeniedError(message="Unknown policy.", details={"policy": policy_code})
        if policy.allow_superuser_bypass and RBACService.is_platform_admin(context):
            return actor
        if policy.requires_platform_admin and not RBACService.is_platform_admin(context):
            raise PermissionDeniedError(message="Platform administrator privileges required.", details={"policy": policy_code})
        if policy.requires_admin and not RBACService.is_admin(context):
            raise PermissionDeniedError(message="Administrator privileges required.", details={"policy": policy_code})
        if policy.requires_owner and not RBACService.is_owner(context):
            raise PermissionDeniedError(message="Owner privileges required.", details={"policy": policy_code})
        if policy.required_roles and not RBACService.has_any_role(context, policy.required_roles):
            raise PermissionDeniedError(message="Required role missing.", details={"policy": policy_code, "required_roles": sorted(policy.required_roles)})
        if policy.required_permissions and not RBACService.has_any_permission(context, policy.required_permissions):
            if policy.allow_self and target_user_id is not None and str(actor.user_id) == str(target_user_id):
                return actor
            raise PermissionDeniedError(message="Required permission missing.", details={"policy": policy_code, "required_permissions": sorted(policy.required_permissions)})
        if policy.allow_self and target_user_id is not None and str(actor.user_id) != str(target_user_id) and not RBACService.is_admin(context):
            raise PermissionDeniedError(message="You may only perform this action on your own account.", details={"policy": policy_code})
        return actor

    @staticmethod
    def assert_resource_exists(resource_type, resource_id):
        definition = ResourceRegistry.get(resource_type)
        if definition is None:
            raise PermissionDeniedError(message="Unknown resource type.", details={"resource_type": resource_type})
        return definition

    @staticmethod
    def assert_known_resource_type(resource_type):
        if not ResourceRegistry.has(resource_type):
            raise PermissionDeniedError(message="Unknown resource type.", details={"resource_type": resource_type})
        return resource_type

    @staticmethod
    def assert_account_resource_owner(actor, resource):
        Assertions.assert_authenticated(actor)
        resource_type = getattr(resource, "resource_type", None)
        if resource_type != ResourceType.USER and resource_type != ResourceType.USER_PROFILE and resource_type != ResourceType.USER_PREFERENCES and resource_type != ResourceType.API_KEY:
            raise PermissionDeniedError(message="Resource is not owner-scoped.")
        owner_id = getattr(resource, "owner_user_id", None)
        if owner_id is None or str(owner_id) != str(actor.user_id):
            raise PermissionDeniedError(message="You do not own this resource.")
        return actor