from django.db import models


class WarehouseStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    SUSPENDED = "suspended", "Suspended"
    ARCHIVED = "archived", "Archived"


class LocationType(models.TextChoices):
    ZONE = "zone", "Zone"
    RACK = "rack", "Rack"
    SHELF = "shelf", "Shelf"
    BIN = "bin", "Bin"
    STAGING = "staging", "Staging Area"
    RECEIVING = "receiving", "Receiving Bay"
    DISPATCH = "dispatch", "Dispatch Bay"
    RETURNS = "returns", "Returns Area"
    QUARANTINE = "quarantine", "Quarantine Area"
    TRANSIT = "transit", "Transit Area"


class LocationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    BLOCKED = "blocked", "Blocked"
    ARCHIVED = "archived", "Archived"


class AssignmentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    REVOKED = "revoked", "Revoked"


class AssignmentRole(models.TextChoices):
    MANAGER = "manager", "Manager"
    SUPERVISOR = "supervisor", "Supervisor"
    OPERATOR = "operator", "Operator"
    RECEIVER = "receiver", "Receiver"
    PICKER = "picker", "Picker"
    PACKER = "packer", "Packer"
    DISPATCHER = "dispatcher", "Dispatcher"
    COUNTER = "counter", "Counter"
    AUDITOR = "auditor", "Auditor"
    VIEWER = "viewer", "Viewer"


class CapacityUnit(models.TextChoices):
    UNIT = "unit", "Unit"
    VOLUME = "volume", "Cubic Metre"
    WEIGHT = "weight", "Kilogram"
    PALLET = "pallet", "Pallet"
    CUSTOM = "custom", "Custom"


class WarehouseType(models.TextChoices):
    STANDARD = "standard", "Standard Warehouse"
    DISTRIBUTION = "distribution", "Distribution Centre"
    STORE = "store", "Store / Branch"
    COLD = "cold", "Cold Storage"
    HAZMAT = "hazmat", "Hazardous Materials"
    CROSS_DOCK = "cross_dock", "Cross-Dock"
    BONDED = "bonded", "Bonded Warehouse"
    VIRTUAL = "virtual", "Virtual Warehouse"


class WarehouseVisibility(models.TextChoices):
    TENANT = "tenant", "Whole Tenant"
    ASSIGNED = "assigned", "Assigned Users Only"
    RESTRICTED = "restricted", "Restricted"


class LocationCapacityEnforcement(models.TextChoices):
    DISABLED = "disabled", "Disabled"
    WARN = "warn", "Warn Only"
    BLOCK = "block", "Block"


class WarehouseCodeStrategy(models.TextChoices):
    AUTO_SEQUENTIAL = "auto_sequential", "Auto Sequential"
    AUTO_SLUG = "auto_slug", "Auto Slug"
    MANUAL = "manual", "Manual"


class LocationCodeStrategy(models.TextChoices):
    AUTO_SEQUENTIAL = "auto_sequential", "Auto Sequential"
    AUTO_HIERARCHICAL = "auto_hierarchical", "Auto Hierarchical"
    MANUAL = "manual", "Manual"


WAREHOUSE_CODE_MAX_LENGTH = 32
WAREHOUSE_NAME_MAX_LENGTH = 128
WAREHOUSE_SLUG_MAX_LENGTH = 64
WAREHOUSE_DESCRIPTION_MAX_LENGTH = 1024
WAREHOUSE_ADDRESS_MAX_LENGTH = 512
WAREHOUSE_CITY_MAX_LENGTH = 128
WAREHOUSE_STATE_MAX_LENGTH = 128
WAREHOUSE_POSTAL_CODE_MAX_LENGTH = 32
WAREHOUSE_COUNTRY_MAX_LENGTH = 2
WAREHOUSE_PHONE_MAX_LENGTH = 32
WAREHOUSE_EMAIL_MAX_LENGTH = 254
WAREHOUSE_TIMEZONE_MAX_LENGTH = 64
WAREHOUSE_CURRENCY_MAX_LENGTH = 3
WAREHOUSE_LATITUDE_DECIMAL_PLACES = 7
WAREHOUSE_LONGITUDE_DECIMAL_PLACES = 7

LOCATION_CODE_MAX_LENGTH = 64
LOCATION_NAME_MAX_LENGTH = 128
LOCATION_SLUG_MAX_LENGTH = 64
LOCATION_DESCRIPTION_MAX_LENGTH = 512
LOCATION_BARCODE_MAX_LENGTH = 128
LOCATION_PATH_MAX_LENGTH = 512
LOCATION_PATH_SEPARATOR = "/"

ASSIGNMENT_NOTES_MAX_LENGTH = 512

SETTINGS_CUSTOM_KEY_MAX_LENGTH = 64
SETTINGS_CUSTOM_VALUE_MAX_LENGTH = 512
SETTINGS_ALLOWED_CUSTOM_KEYS_MAX = 64

CAPACITY_CUSTOM_UNIT_MAX_LENGTH = 32
CAPACITY_NOTES_MAX_LENGTH = 512

WAREHOUSE_CODE_PREFIX = "WH"
LOCATION_CODE_PREFIX = "LOC"
WAREHOUSE_CODE_SEQUENCE_WIDTH = 4
LOCATION_CODE_SEQUENCE_WIDTH = 4

WAREHOUSE_MAX_DEPTH = 1
LOCATION_MAX_DEPTH = 6

DEFAULT_LOCATION_CAPACITY_ENFORCEMENT = LocationCapacityEnforcement.WARN
DEFAULT_WAREHOUSE_VISIBILITY = WarehouseVisibility.TENANT
DEFAULT_WAREHOUSE_CODE_STRATEGY = WarehouseCodeStrategy.AUTO_SEQUENTIAL
DEFAULT_LOCATION_CODE_STRATEGY = LocationCodeStrategy.AUTO_HIERARCHICAL

WAREHOUSE_CONFIGURABLE_SETTINGS = (
    "default_receiving_location_id",
    "default_dispatch_location_id",
    "default_returns_location_id",
    "default_quarantine_location_id",
    "allow_negative_stock",
    "require_location_on_movement",
    "require_bin_on_movement",
    "require_assignment_for_operations",
    "location_capacity_enforcement",
    "code_strategy",
    "location_code_strategy",
    "barcode_prefix",
    "label_template",
    "operating_hours",
    "timezone_override",
    "currency_override",
    "custom_labels",
    "custom_units",
    "custom_priorities",
)

WAREHOUSE_IMMUTABLE_SETTINGS = (
    "tenant_id",
    "warehouse_id",
    "created_at",
    "created_by",
)

RESERVED_WAREHOUSE_SLUGS = (
    "admin",
    "api",
    "system",
    "internal",
    "root",
    "new",
    "create",
    "default",
    "all",
    "none",
    "null",
)

RESERVED_LOCATION_CODES = (
    "root",
    "system",
    "default",
    "none",
    "null",
)