from apps.common.constants import TENANT_ADMIN_ROLES, TENANT_STAFF_ROLES, UserRole


def role_is_owner(role):
    return role == UserRole.BUSINESS_OWNER


def role_is_admin(role):
    return role in TENANT_ADMIN_ROLES


def role_is_staff(role):
    return role in TENANT_STAFF_ROLES or role in TENANT_ADMIN_ROLES


def role_hierarchy():
    return {
        "owner": sorted(TENANT_ADMIN_ROLES & {UserRole.BUSINESS_OWNER}),
        "admin": sorted(TENANT_ADMIN_ROLES),
        "staff": sorted(TENANT_STAFF_ROLES),
    }