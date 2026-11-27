from django.db import models



AUDIT_ACTOR_IP_MAX_LENGTH = 45
AUDIT_TARGET_TYPE_MAX_LENGTH = 64
AUDIT_USER_AGENT_MAX_LENGTH = 500
AUDIT_ACTION_MAX_LENGTH = 64

class UserRole(models.TextChoices):
    SYSTEM_ADMIN = "system_admin", "System Administrator"
    BUSINESS_OWNER = "business_owner", "Business Owner"
    OPERATIONS_MANAGER = "operations_manager", "Operations Manager"
    STOCK_CONTROLLER = "stock_controller", "Inventory / Stock Controller"
    WAREHOUSE_MANAGER = "warehouse_manager", "Warehouse Manager"
    WAREHOUSE_STAFF = "warehouse_staff", "Warehouse Staff"
    PROCUREMENT_OFFICER = "procurement_officer", "Procurement Officer"
    SALES_REPRESENTATIVE = "sales_representative", "Sales Representative"
    FINANCE_STAFF = "finance_staff", "Finance / Accounts Staff"
    AUDITOR = "auditor", "Auditor / Read-only User"


class AuditAction(models.TextChoices):
    CREATE = "create", "Create"
    UPDATE = "update", "Update"
    DELETE = "delete", "Delete"
    SOFT_DELETE = "soft_delete", "Soft Delete"
    RESTORE = "restore", "Restore"
    APPROVE = "approve", "Approve"
    REJECT = "reject", "Reject"
    POST = "post", "Post"
    CANCEL = "cancel", "Cancel"
    
    # Accounts audits
    LOGIN = "login", "Login"
    LOGIN_SUCCESS = "login_success", "Login Success"
    LOGIN_FAILED = "login_failed", "Login Failed"
    LOGIN_BLOCKED = "login_blocked", "Login Blocked"
    LOGIN_LOCKED = "login_locked", "Login Locked"
    LOGIN_MFA_REQUIRED = "login_mfa_required", "Login MFA Required"
    LOGOUT = "logout", "Logout"
    LOGOUT_ALL = "logout_all", "Logout All Sessions"

    MFA_ENROLLED = "mfa_enrolled", "MFA Enrolled"
    MFA_ENABLED = "mfa_enabled", "MFA Enabled"
    MFA_DISABLED = "mfa_disabled", "MFA Disabled"
    MFA_VERIFIED = "mfa_verified", "MFA Verified"
    MFA_FAILED = "mfa_failed", "MFA Failed"
    MFA_BACKUP_CODES_REGENERATED = "mfa_backup_codes_regenerated", "MFA Backup Codes Regenerated"
    MFA_DEVICE_REMOVED = "mfa_device_removed", "MFA Device Removed"

    PASSWORD_CHANGED = "password_changed", "Password Changed"
    PASSWORD_RESET_REQUESTED = "password_reset_requested", "Password Reset Requested"
    PASSWORD_RESET_CONFIRMED = "password_reset_confirmed", "Password Reset Confirmed"
    PASSWORD_RESET_FAILED = "password_reset_failed", "Password Reset Failed"
    PASSWORD_POLICY_VIOLATION = "password_policy_violation", "Password Policy Violation"

    EMAIL_VERIFICATION_SENT = "email_verification_sent", "Email Verification Sent"
    EMAIL_VERIFIED = "email_verified", "Email Verified"
    EMAIL_VERIFICATION_FAILED = "email_verification_failed", "Email Verification Failed"

    SESSION_CREATED = "session_created", "Session Created"
    SESSION_REVOKED = "session_revoked", "Session Revoked"
    SESSION_EXPIRED = "session_expired", "Session Expired"
    SESSION_IDLE_EXPIRED = "session_idle_expired", "Session Idle Expired"

    API_KEY_CREATED = "api_key_created", "API Key Created"
    API_KEY_REVOKED = "api_key_revoked", "API Key Revoked"
    API_KEY_EXPIRED = "api_key_expired", "API Key Expired"
    API_KEY_USED = "api_key_used", "API Key Used"

    INVITATION_SENT = "invitation_sent", "Invitation Sent"
    INVITATION_ACCEPTED = "invitation_accepted", "Invitation Accepted"
    INVITATION_REVOKED = "invitation_revoked", "Invitation Revoked"
    INVITATION_EXPIRED = "invitation_expired", "Invitation Expired"

    USER_REGISTERED = "user_registered", "User Registered"
    USER_ACTIVATED = "user_activated", "User Activated"
    USER_DEACTIVATED = "user_deactivated", "User Deactivated"
    USER_SUSPENDED = "user_suspended", "User Suspended"
    USER_UNLOCKED = "user_unlocked", "User Unlocked"
    USER_DELETED = "user_deleted", "User Deleted"
    USER_RESTORED = "user_restored", "User Restored"

    PROFILE_UPDATED = "profile_updated", "Profile Updated"
    AVATAR_UPDATED = "avatar_updated", "Avatar Updated"
    AVATAR_REMOVED = "avatar_removed", "Avatar Removed"
    PREFERENCES_UPDATED = "preferences_updated", "Preferences Updated"

    ROLE_ASSIGNED = "role_assigned", "Role Assigned"
    ROLE_REVOKED = "role_revoked", "Role Revoked"
    PERMISSION_GRANTED = "permission_granted", "Permission Granted"
    PERMISSION_REVOKED = "permission_revoked", "Permission Revoked"

    EXPORT = "export", "Export"
    IMPORT = "import", "Import"
    RECOVERY = "recovery", "Recovery"


class SortDirection(models.TextChoices):
    ASC = "asc", "Ascending"
    DESC = "desc", "Descending"


DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100
MIN_PAGE_SIZE = 1

AUDIT_ACTOR_IP_MAX_LENGTH = 45
AUDIT_USER_AGENT_MAX_LENGTH = 512
AUDIT_TARGET_TYPE_MAX_LENGTH = 128

TENANT_ADMIN_ROLES = frozenset({UserRole.SYSTEM_ADMIN, UserRole.BUSINESS_OWNER})
TENANT_STAFF_ROLES = frozenset({
    UserRole.OPERATIONS_MANAGER,
    UserRole.STOCK_CONTROLLER,
    UserRole.WAREHOUSE_MANAGER,
    UserRole.WAREHOUSE_STAFF,
    UserRole.PROCUREMENT_OFFICER,
    UserRole.SALES_REPRESENTATIVE,
    UserRole.FINANCE_STAFF,
})
READ_ONLY_ROLES = frozenset({UserRole.AUDITOR})