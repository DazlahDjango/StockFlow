# apps/reporting/constants.py
from django.db import models


REPORT_KEY_MAX_LENGTH = 64
REPORT_NAME_MAX_LENGTH = 128
REPORT_DESCRIPTION_MAX_LENGTH = 512
REPORT_CATEGORY_MAX_LENGTH = 64

SNAPSHOT_DATE_FORMAT = "%Y-%m-%d"
SNAPSHOT_GRANULARITY_DAILY = "daily"
SNAPSHOT_GRANULARITY_WEEKLY = "weekly"
SNAPSHOT_GRANULARITY_MONTHLY = "monthly"
SNAPSHOT_GRANULARITY_CHOICES = [
    (SNAPSHOT_GRANULARITY_DAILY, "Daily"),
    (SNAPSHOT_GRANULARITY_WEEKLY, "Weekly"),
    (SNAPSHOT_GRANULARITY_MONTHLY, "Monthly"),
]

AGGREGATE_PERIOD_DAY = "day"
AGGREGATE_PERIOD_WEEK = "week"
AGGREGATE_PERIOD_MONTH = "month"
AGGREGATE_PERIOD_QUARTER = "quarter"
AGGREGATE_PERIOD_YEAR = "year"
AGGREGATE_PERIOD_CHOICES = [
    (AGGREGATE_PERIOD_DAY, "Day"),
    (AGGREGATE_PERIOD_WEEK, "Week"),
    (AGGREGATE_PERIOD_MONTH, "Month"),
    (AGGREGATE_PERIOD_QUARTER, "Quarter"),
    (AGGREGATE_PERIOD_YEAR, "Year"),
]

ACTIVITY_SOURCE_ACCOUNTS = "accounts"
ACTIVITY_SOURCE_TENANTS = "tenants"
ACTIVITY_SOURCE_CATALOG = "catalog"
ACTIVITY_SOURCE_WAREHOUSE = "warehouse"
ACTIVITY_SOURCE_SUPPLIERS = "suppliers"
ACTIVITY_SOURCE_PROCUREMENT = "procurement"
ACTIVITY_SOURCE_INVENTORY = "inventory"
ACTIVITY_SOURCE_SALES = "sales"
ACTIVITY_SOURCE_REPORTING = "reporting"
ACTIVITY_SOURCE_CHOICES = [
    (ACTIVITY_SOURCE_ACCOUNTS, "Accounts"),
    (ACTIVITY_SOURCE_TENANTS, "Tenants"),
    (ACTIVITY_SOURCE_CATALOG, "Catalog"),
    (ACTIVITY_SOURCE_WAREHOUSE, "Warehouse"),
    (ACTIVITY_SOURCE_SUPPLIERS, "Suppliers"),
    (ACTIVITY_SOURCE_PROCUREMENT, "Procurement"),
    (ACTIVITY_SOURCE_INVENTORY, "Inventory"),
    (ACTIVITY_SOURCE_SALES, "Sales"),
    (ACTIVITY_SOURCE_REPORTING, "Reporting"),
]

EXPORT_FORMAT_CSV = "csv"
EXPORT_FORMAT_XLSX = "xlsx"
EXPORT_FORMAT_PDF = "pdf"
EXPORT_FORMAT_CHOICES = [
    (EXPORT_FORMAT_CSV, "CSV"),
    (EXPORT_FORMAT_XLSX, "XLSX"),
    (EXPORT_FORMAT_PDF, "PDF"),
]

EXPORT_STATUS_PENDING = "pending"
EXPORT_STATUS_RUNNING = "running"
EXPORT_STATUS_COMPLETED = "completed"
EXPORT_STATUS_FAILED = "failed"
EXPORT_STATUS_CANCELLED = "cancelled"
EXPORT_STATUS_CHOICES = [
    (EXPORT_STATUS_PENDING, "Pending"),
    (EXPORT_STATUS_RUNNING, "Running"),
    (EXPORT_STATUS_COMPLETED, "Completed"),
    (EXPORT_STATUS_FAILED, "Failed"),
    (EXPORT_STATUS_CANCELLED, "Cancelled"),
]
EXPORT_STATUS_TERMINAL = [
    EXPORT_STATUS_COMPLETED,
    EXPORT_STATUS_FAILED,
    EXPORT_STATUS_CANCELLED,
]

EXPORT_JOB_DEFAULT_RETENTION_DAYS = 7
EXPORT_JOB_MAX_RETENTION_DAYS = 90
EXPORT_JOB_MAX_ROWS = 100000

SAVED_REPORT_VISIBILITY_PRIVATE = "private"
SAVED_REPORT_VISIBILITY_TENANT = "tenant"
SAVED_REPORT_VISIBILITY_ROLE = "role"
SAVED_REPORT_VISIBILITY_CHOICES = [
    (SAVED_REPORT_VISIBILITY_PRIVATE, "Private"),
    (SAVED_REPORT_VISIBILITY_TENANT, "Tenant"),
    (SAVED_REPORT_VISIBILITY_ROLE, "Role"),
]

SAVED_REPORT_NAME_MAX_LENGTH = 128
SAVED_REPORT_DESCRIPTION_MAX_LENGTH = 512

REPORT_PERIOD_DEFAULT_DAYS = 30
REPORT_PERIOD_MAX_DAYS = 3660
REPORT_PERIOD_MIN_DAYS = 1

REPORT_TIMEZONE_FALLBACK = "UTC"

REPORT_CACHE_KEY_PREFIX = "reporting"
REPORT_CACHE_DEFAULT_TTL_SECONDS = 60
REPORT_CACHE_MAX_TTL_SECONDS = 3600

REPORT_SCOPE_HEADER_TENANT = "HTTP_X_TENANT_SLUG"
REPORT_SCOPE_HEADER_WAREHOUSE = "HTTP_X_WAREHOUSE_ID"

ACTIVITY_FEED_DEFAULT_LIMIT = 20
ACTIVITY_FEED_MAX_LIMIT = 200

ACTIVITY_FEED_ACTION_MAX_LENGTH = 64
ACTIVITY_FEED_TARGET_TYPE_MAX_LENGTH = 64
ACTIVITY_FEED_TARGET_ID_MAX_LENGTH = 64


class SnapshotKind(models.TextChoices):
    STOCK = "stock", "Stock"
    MOVEMENT = "movement", "Movement"
    SALES = "sales", "Sales"
    PROCUREMENT = "procurement", "Procurement"
    SUPPLIER = "supplier", "Supplier"
    WAREHOUSE = "warehouse", "Warehouse"


class AggregateKind(models.TextChoices):
    STOCK = "stock", "Stock"
    MOVEMENT = "movement", "Movement"
    SALES = "sales", "Sales"
    PROCUREMENT = "procurement", "Procurement"
    SUPPLIER = "supplier", "Supplier"
    WAREHOUSE = "warehouse", "Warehouse"


class ReportCategory(models.TextChoices):
    DASHBOARD = "dashboard", "Dashboard"
    INVENTORY = "inventory", "Inventory"
    PROCUREMENT = "procurement", "Procurement"
    SALES = "sales", "Sales"
    SUPPLIERS = "suppliers", "Suppliers"
    WAREHOUSE = "warehouse", "Warehouse"
    ACTIVITY = "activity", "Activity"
    FINANCE = "finance", "Finance"


REPORT_KEYS = {
    "dashboard.composite": "dashboard.composite",
    "kpi": "kpi",
    "inventory.overview": "inventory.overview",
    "stock.by_location": "stock.by_location",
    "stock.by_category": "stock.by_category",
    "stock.low": "stock.low",
    "stock.summary": "stock.summary",
    "top_moving_products": "top_moving_products",
    "purchase_order.summary": "purchase_order.summary",
    "recent_activity": "recent_activity",
    "movement.history": "movement.history",
    "sales.summary": "sales.summary",
    "supplier.summary": "supplier.summary",
    "warehouse.utilization": "warehouse.utilization",
}