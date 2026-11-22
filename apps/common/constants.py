from django.db import models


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
    LOGIN = "login", "Login"
    LOGOUT = "logout", "Logout"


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