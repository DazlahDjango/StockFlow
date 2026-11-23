from dataclasses import dataclass, field
from enum import Enum


class ResourceType(str, Enum):
    USER = "user"
    USER_PROFILE = "user_profile"
    USER_PREFERENCES = "user_preferences"
    ROLE = "role"
    PERMISSION = "permission"
    SESSION = "session"
    MFA_DEVICE = "mfa_device"
    API_KEY = "api_key"
    INVITATION = "invitation"
    LOGIN_ATTEMPT = "login_attempt"
    PASSWORD_HISTORY = "password_history"
    EMAIL_VERIFICATION = "email_verification"
    PASSWORD_RESET = "password_reset"


@dataclass(frozen=True)
class ResourceDefinition:
    resource_type: ResourceType
    tenant_scoped: bool
    owner_scoped: bool
    soft_deleted: bool
    audited: bool = True
    description: str = ""


class ResourceRegistry:
    _DEFINITIONS = {}

    @classmethod
    def register(cls, definition):
        cls._DEFINITIONS[definition.resource_type] = definition
        return definition

    @classmethod
    def get(cls, resource_type):
        try:
            return cls._DEFINITIONS.get(ResourceType(resource_type))
        except ValueError:
            return None

    @classmethod
    def has(cls, resource_type):
        try:
            return ResourceType(resource_type) in cls._DEFINITIONS
        except ValueError:
            return False

    @classmethod
    def all(cls):
        return dict(cls._DEFINITIONS)

    @classmethod
    def clear(cls):
        cls._DEFINITIONS.clear()


ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.USER, tenant_scoped=False, owner_scoped=False, soft_deleted=True, description="Account identity record"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.USER_PROFILE, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="Extended user profile"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.USER_PREFERENCES, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="User notification and display preferences"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.ROLE, tenant_scoped=True, owner_scoped=False, soft_deleted=True, description="Tenant-scoped role definition"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.PERMISSION, tenant_scoped=True, owner_scoped=False, soft_deleted=True, description="Permission definition (system or tenant-custom)"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.SESSION, tenant_scoped=True, owner_scoped=True, soft_deleted=True, description="Authenticated session"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.MFA_DEVICE, tenant_scoped=True, owner_scoped=True, soft_deleted=True, description="MFA device enrollment"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.API_KEY, tenant_scoped=True, owner_scoped=True, soft_deleted=True, description="API key"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.INVITATION, tenant_scoped=True, owner_scoped=False, soft_deleted=False, description="Tenant invitation"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.LOGIN_ATTEMPT, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="Login attempt record"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.PASSWORD_HISTORY, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="Password history entry"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.EMAIL_VERIFICATION, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="Email verification record"))
ResourceRegistry.register(ResourceDefinition(resource_type=ResourceType.PASSWORD_RESET, tenant_scoped=False, owner_scoped=True, soft_deleted=True, description="Password reset record"))