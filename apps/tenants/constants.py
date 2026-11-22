from django.db import models


class TenantStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    ARCHIVED = "archived", "Archived"


class MembershipStatus(models.TextChoices):
    INVITED = "invited", "Invited"
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    REMOVED = "removed", "Removed"


class InvitationStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACCEPTED = "accepted", "Accepted"
    DECLINED = "declined", "Declined"
    REVOKED = "revoked", "Revoked"
    EXPIRED = "expired", "Expired"


class DomainStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    VERIFIED = "verified", "Verified"
    FAILED = "failed", "Failed"


class QuotaKey(models.TextChoices):
    USERS = "users", "Users"
    WAREHOUSES = "warehouses", "Warehouses"
    PRODUCTS = "products", "Products"
    STORAGE_MB = "storage_mb", "Storage (MB)"

DEFAULT_QUOTAS = {
    QuotaKey.USERS: 25,
    QuotaKey.WAREHOUSES: 5,
    QuotaKey.PRODUCTS: 5000,
    QuotaKey.STORAGE_MB: 10240,
}

TENANT_SLUG_MAX_LENGTH = 63
TENANT_NAME_MAX_LENGTH = 200
TENANT_LEGAL_NAME_MAX_LENGTH = 255
TENANT_CONTACT_EMAIL_MAX_LENGTH = 254
TENANT_CONTACT_PHONE_MAX_LENGTH = 32
TENANT_COUNTRY_CODE_LENGTH = 2
TENANT_CURRENCY_CODE_LENGTH = 3
TENANT_TIMEZONE_MAX_LENGTH = 64

MEMBERSHIP_ROLE_MAX_LENGTH = 32
MEMBERSHIP_STATUS_MAX_LENGTH = 16

INVITATION_TOKEN_LENGTH = 64
INVITATION_EMAIL_MAX_LENGTH = 254
INVITATION_TTL_HOURS = 72
INVITATION_RESEND_COOLDOWN_MINUTES = 5

DOMAIN_HOSTNAME_MAX_LENGTH = 253
DOMAIN_VERIFICATION_TOKEN_LENGTH = 32

TENANT_EXEMPT_PATH_PREFIXES = (
    "/api/v1/auth/",
    "/api/v1/tenants/",
    "/api/v1/schema/",
    "/api/v1/docs/",
    "/api/v1/health/",
    "/api/v1/invitations/",
    "/admin/",
)

DEFAULT_CURRENCY = "KES"
DEFAULT_TIMEZONE = "Africa/Nairobi"
DEFAULT_COUNTRY = "KE"

OWNER_ROLES = frozenset({"business_owner"})
ADMIN_ROLES = frozenset({"system_admin", "business_owner"})
MEMBER_ROLES = frozenset({
    "operations_manager",
    "stock_controller",
    "warehouse_manager",
    "warehouse_staff",
    "procurement_officer",
    "sales_representative",
    "finance_staff",
    "auditor",
})



TENANT_CACHE_PREFIX = "tenants"
TENANT_CACHE_TTL_SECONDS = 60
MEMBERSHIP_CACHE_PREFIX = "memberships"
MEMBERSHIP_CACHE_TTL_SECONDS = 60