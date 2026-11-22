from apps.common.exceptions import DomainError


class TenantError(DomainError):
    code = "tenant_error"
    default_message = "A tenant-related error occurred."


class TenantNotFound(TenantError):
    code = "tenant_not_found"
    default_message = "The tenant could not be found."


class TenantInactive(TenantError):
    code = "tenant_inactive"
    default_message = "This tenant is not active."


class TenantSuspended(TenantError):
    code = "tenant_suspended"
    default_message = "This tenant has been suspended."


class TenantArchived(TenantError):
    code = "tenant_archived"
    default_message = "This tenant has been archived."


class TenantSlugTaken(TenantError):
    code = "tenant_slug_taken"
    default_message = "This tenant slug is already in use."


class TenantSlugReserved(TenantError):
    code = "tenant_slug_reserved"
    default_message = "This tenant slug is reserved and cannot be used."


class MembershipError(DomainError):
    code = "membership_error"
    default_message = "A membership-related error occurred."


class MembershipNotFound(MembershipError):
    code = "membership_not_found"
    default_message = "The membership could not be found."


class MembershipExists(MembershipError):
    code = "membership_exists"
    default_message = "This user already has a membership in this tenant."


class MembershipInactive(MembershipError):
    code = "membership_inactive"
    default_message = "This membership is not active."


class MembershipSuspended(MembershipError):
    code = "membership_suspended"
    default_message = "This membership has been suspended."


class MembershipRemoved(MembershipError):
    code = "membership_removed"
    default_message = "This membership has been removed."


class InvalidRole(MembershipError):
    code = "invalid_role"
    default_message = "The provided role is not valid for this tenant."


class RoleChangeForbidden(MembershipError):
    code = "role_change_forbidden"
    default_message = "This role change is not permitted."


class LastOwnerRemovalForbidden(MembershipError):
    code = "last_owner_removal_forbidden"
    default_message = "The last owner of a tenant cannot be removed or demoted."


class InvitationError(DomainError):
    code = "invitation_error"
    default_message = "An invitation-related error occurred."


class InvitationNotFound(InvitationError):
    code = "invitation_not_found"
    default_message = "The invitation could not be found."


class InvitationExpired(InvitationError):
    code = "invitation_expired"
    default_message = "This invitation has expired."


class InvitationAlreadyAccepted(InvitationError):
    code = "invitation_already_accepted"
    default_message = "This invitation has already been accepted."


class InvitationAlreadyRevoked(InvitationError):
    code = "invitation_already_revoked"
    default_message = "This invitation has already been revoked."


class InvitationCooldown(InvitationError):
    code = "invitation_cooldown"
    default_message = "Please wait before resending this invitation."


class DomainErrorBase(DomainError):
    code = "domain_error"
    default_message = "A domain-related error occurred."


class DomainNotFound(DomainErrorBase):
    code = "domain_not_found"
    default_message = "The tenant domain could not be found."


class DomainAlreadyExists(DomainErrorBase):
    code = "domain_already_exists"
    default_message = "This domain is already registered."


class DomainVerificationFailed(DomainErrorBase):
    code = "domain_verification_failed"
    default_message = "Domain verification failed."


class SettingsError(DomainError):
    code = "settings_error"
    default_message = "A settings-related error occurred."


class InvalidSettings(SettingsError):
    code = "invalid_settings"
    default_message = "The provided settings are invalid."


class QuotaError(DomainError):
    code = "quota_error"
    default_message = "A quota-related error occurred."


class QuotaExceeded(QuotaError):
    code = "quota_exceeded"
    default_message = "The requested operation exceeds the tenant's quota."


class QuotaNotConfigured(QuotaError):
    code = "quota_not_configured"
    default_message = "No quota is configured for this resource."


class CrossTenantAccessDenied(DomainError):
    code = "cross_tenant_access_denied"
    default_message = "Access to another tenant's data is not permitted."