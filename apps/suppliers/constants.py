# apps/suppliers/constants.py

from django.db import models


class SupplierStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    BLOCKED = "blocked", "Blocked"
    ARCHIVED = "archived", "Archived"


class SupplierType(models.TextChoices):
    MANUFACTURER = "manufacturer", "Manufacturer"
    DISTRIBUTOR = "distributor", "Distributor"
    WHOLESALER = "wholesaler", "Wholesaler"
    RETAILER = "retailer", "Retailer"
    SERVICE_PROVIDER = "service_provider", "Service Provider"
    CONTRACTOR = "contractor", "Contractor"
    INDIVIDUAL = "individual", "Individual"
    OTHER = "other", "Other"


class SupplierContactRole(models.TextChoices):
    PRIMARY = "primary", "Primary"
    SALES = "sales", "Sales"
    ACCOUNTS = "accounts", "Accounts"
    LOGISTICS = "logistics", "Logistics"
    TECHNICAL = "technical", "Technical"
    ESCALATION = "escalation", "Escalation"
    OTHER = "other", "Other"


class SupplierAddressType(models.TextChoices):
    BILLING = "billing", "Billing"
    SHIPPING = "shipping", "Shipping"
    REGISTERED = "registered", "Registered"
    WAREHOUSE = "warehouse", "Warehouse"
    RETURNS = "returns", "Returns"
    OTHER = "other", "Other"


class SupplierDocumentType(models.TextChoices):
    CONTRACT = "contract", "Contract"
    TAX_CERTIFICATE = "tax_certificate", "Tax Certificate"
    REGISTRATION = "registration", "Registration"
    INSURANCE = "insurance", "Insurance"
    COMPLIANCE = "compliance", "Compliance"
    BANK_LETTER = "bank_letter", "Bank Letter"
    PRICE_LIST = "price_list", "Price List"
    OTHER = "other", "Other"


class SupplierDocumentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    EXPIRED = "expired", "Expired"


class SupplierBankAccountType(models.TextChoices):
    BANK = "bank", "Bank"
    MOBILE_MONEY = "mobile_money", "Mobile Money"
    WALLET = "wallet", "Wallet"
    OTHER = "other", "Other"


class SupplierNoteVisibility(models.TextChoices):
    INTERNAL = "internal", "Internal"
    RESTRICTED = "restricted", "Restricted"
    FINANCE = "finance", "Finance"


class SupplierRiskLevel(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    CRITICAL = "critical", "Critical"


class SupplierPaymentTerm(models.TextChoices):
    PREPAID = "prepaid", "Prepaid"
    DUE_ON_RECEIPT = "due_on_receipt", "Due on Receipt"
    NET_7 = "net_7", "Net 7"
    NET_15 = "net_15", "Net 15"
    NET_30 = "net_30", "Net 30"
    NET_45 = "net_45", "Net 45"
    NET_60 = "net_60", "Net 60"
    NET_90 = "net_90", "Net 90"
    CUSTOM = "custom", "Custom"


class SupplierCapability(models.TextChoices):
    IMPORT = "import", "Import"
    EXPORT = "export", "Export"
    DROPSHIP = "dropship", "Dropship"
    CONSIGNMENT = "consignment", "Consignment"
    PARTIAL_DELIVERY = "partial_delivery", "Partial Delivery"
    RETURNS = "returns", "Returns"
    CUSTOM_PACKAGING = "custom_packaging", "Custom Packaging"


class SupplierAuditAction(models.TextChoices):
    CREATED = "supplier_created", "Supplier Created"
    UPDATED = "supplier_updated", "Supplier Updated"
    STATUS_CHANGED = "supplier_status_changed", "Supplier Status Changed"
    ACTIVATED = "supplier_activated", "Supplier Activated"
    DEACTIVATED = "supplier_deactivated", "Supplier Deactivated"
    BLOCKED = "supplier_blocked", "Supplier Blocked"
    UNBLOCKED = "supplier_unblocked", "Supplier Unblocked"
    ARCHIVED = "supplier_archived", "Supplier Archived"
    RESTORED = "supplier_restored", "Supplier Restored"
    DELETED = "supplier_deleted", "Supplier Deleted"
    CONTACT_CREATED = "supplier_contact_created", "Supplier Contact Created"
    CONTACT_UPDATED = "supplier_contact_updated", "Supplier Contact Updated"
    CONTACT_DELETED = "supplier_contact_deleted", "Supplier Contact Deleted"
    CONTACT_SET_PRIMARY = "supplier_contact_set_primary", "Supplier Contact Set Primary"
    ADDRESS_CREATED = "supplier_address_created", "Supplier Address Created"
    ADDRESS_UPDATED = "supplier_address_updated", "Supplier Address Updated"
    ADDRESS_DELETED = "supplier_address_deleted", "Supplier Address Deleted"
    DOCUMENT_UPLOADED = "supplier_document_uploaded", "Supplier Document Uploaded"
    DOCUMENT_UPDATED = "supplier_document_updated", "Supplier Document Updated"
    DOCUMENT_REPLACED = "supplier_document_replaced", "Supplier Document Replaced"
    DOCUMENT_APPROVED = "supplier_document_approved", "Supplier Document Approved"
    DOCUMENT_REJECTED = "supplier_document_rejected", "Supplier Document Rejected"
    DOCUMENT_DELETED = "supplier_document_deleted", "Supplier Document Deleted"
    DOCUMENT_DOWNLOADED = "supplier_document_downloaded", "Supplier Document Downloaded"
    BANK_ACCOUNT_CREATED = "supplier_bank_account_created", "Supplier Bank Account Created"
    BANK_ACCOUNT_UPDATED = "supplier_bank_account_updated", "Supplier Bank Account Updated"
    BANK_ACCOUNT_DELETED = "supplier_bank_account_deleted", "Supplier Bank Account Deleted"
    BANK_ACCOUNT_VERIFIED = "supplier_bank_account_verified", "Supplier Bank Account Verified"
    CATEGORY_CREATED = "supplier_category_created", "Supplier Category Created"
    CATEGORY_UPDATED = "supplier_category_updated", "Supplier Category Updated"
    CATEGORY_DELETED = "supplier_category_deleted", "Supplier Category Deleted"
    NOTE_CREATED = "supplier_note_created", "Supplier Note Created"
    NOTE_UPDATED = "supplier_note_updated", "Supplier Note Updated"
    NOTE_DELETED = "supplier_note_deleted", "Supplier Note Deleted"
    IMPORT_STARTED = "supplier_import_started", "Supplier Import Started"
    IMPORT_COMPLETED = "supplier_import_completed", "Supplier Import Completed"
    IMPORT_FAILED = "supplier_import_failed", "Supplier Import Failed"
    EXPORT_STARTED = "supplier_export_started", "Supplier Export Started"
    EXPORT_COMPLETED = "supplier_export_completed", "Supplier Export Completed"


class SupplierSettingKey(models.TextChoices):
    REQUIRE_CODE = "require_code", "Require Supplier Code"
    CODE_PREFIX = "code_prefix", "Supplier Code Prefix"
    CODE_SEQUENCE_PADDING = "code_sequence_padding", "Supplier Code Sequence Padding"
    AUTO_GENERATE_CODE = "auto_generate_code", "Auto Generate Supplier Code"
    REQUIRE_TAX_ID = "require_tax_id", "Require Tax ID"
    REQUIRE_PRIMARY_CONTACT = "require_primary_contact", "Require Primary Contact"
    REQUIRE_BILLING_ADDRESS = "require_billing_address", "Require Billing Address"
    REQUIRE_APPROVED_DOCUMENTS = "require_approved_documents", "Require Approved Documents"
    REQUIRE_BANK_VERIFICATION = "require_bank_verification", "Require Bank Verification"
    ALLOW_DUPLICATE_NAMES = "allow_duplicate_names", "Allow Duplicate Names"
    ALLOW_MULTIPLE_PRIMARY_CONTACTS = "allow_multiple_primary_contacts", "Allow Multiple Primary Contacts"
    ALLOW_SELF_REACTIVATION = "allow_self_reactivation", "Allow Self Reactivation"
    DEFAULT_PAYMENT_TERM = "default_payment_term", "Default Payment Term"
    DEFAULT_CURRENCY = "default_currency", "Default Currency"
    DEFAULT_RISK_LEVEL = "default_risk_level", "Default Risk Level"
    DEFAULT_COUNTRY = "default_country", "Default Country"
    DOCUMENT_EXPIRY_WARNING_DAYS = "document_expiry_warning_days", "Document Expiry Warning Days"
    DOCUMENT_MAX_SIZE_MB = "document_max_size_mb", "Document Max Size MB"
    DOCUMENT_ALLOWED_EXTENSIONS = "document_allowed_extensions", "Document Allowed Extensions"
    BANK_ACCOUNT_REQUIRES_VERIFICATION = "bank_account_requires_verification", "Bank Account Requires Verification"
    BLOCKED_SUPPLIERS_BLOCK_PROCUREMENT = "blocked_suppliers_block_procurement", "Blocked Suppliers Block Procurement"
    ARCHIVE_RETENTION_DAYS = "archive_retention_days", "Archive Retention Days"
    AUDIT_RETENTION_DAYS = "audit_retention_days", "Audit Retention Days"
    ENABLE_SUPPLIER_PORTAL = "enable_supplier_portal", "Enable Supplier Portal"
    ENABLE_RISK_SCORING = "enable_risk_scoring", "Enable Risk Scoring"
    ENABLE_PERFORMANCE_TRACKING = "enable_performance_tracking", "Enable Performance Tracking"


class SupplierCapabilityFlag(models.TextChoices):
    CAN_BE_PURCHASED_FROM = "can_be_purchased_from", "Can Be Purchased From"
    CAN_RECEIVE_RETURNS = "can_receive_returns", "Can Receive Returns"
    CAN_ISSUE_CREDIT = "can_issue_credit", "Can Issue Credit"
    CAN_DROPSHIP = "can_dropship", "Can Dropship"
    CAN_HANDLE_CUSTOMS = "can_handle_customs", "Can Handle Customs"
    CAN_PROVIDE_WARRANTY = "can_provide_warranty", "Can Provide Warranty"
    CAN_PROVIDE_TECHNICAL_SUPPORT = "can_provide_technical_support", "Can Provide Technical Support"


class SupplierQuotaKey(models.TextChoices):
    MAX_SUPPLIERS = "max_suppliers", "Max Suppliers"
    MAX_CONTACTS_PER_SUPPLIER = "max_contacts_per_supplier", "Max Contacts Per Supplier"
    MAX_ADDRESSES_PER_SUPPLIER = "max_addresses_per_supplier", "Max Addresses Per Supplier"
    MAX_DOCUMENTS_PER_SUPPLIER = "max_documents_per_supplier", "Max Documents Per Supplier"
    MAX_BANK_ACCOUNTS_PER_SUPPLIER = "max_bank_accounts_per_supplier", "Max Bank Accounts Per Supplier"
    MAX_CATEGORIES = "max_categories", "Max Categories"
    MAX_NOTES_PER_SUPPLIER = "max_notes_per_supplier", "Max Notes Per Supplier"
    MAX_STORAGE_MB = "max_storage_mb", "Max Storage MB"


class SupplierSortField(models.TextChoices):
    NAME = "name", "Name"
    CODE = "code", "Code"
    STATUS = "status", "Status"
    TYPE = "type", "Type"
    RISK_LEVEL = "risk_level", "Risk Level"
    CREATED_AT = "created_at", "Created At"
    UPDATED_AT = "updated_at", "Updated At"


class SupplierSortDirection(models.TextChoices):
    ASC = "asc", "Ascending"
    DESC = "desc", "Descending"


SUPPLIER_NAME_MAX_LENGTH = 255
SUPPLIER_LEGAL_NAME_MAX_LENGTH = 255
SUPPLIER_CODE_MAX_LENGTH = 64
SUPPLIER_SLUG_MAX_LENGTH = 128
SUPPLIER_EMAIL_MAX_LENGTH = 254
SUPPLIER_PHONE_MAX_LENGTH = 32
SUPPLIER_WEBSITE_MAX_LENGTH = 255
SUPPLIER_TAX_ID_MAX_LENGTH = 64
SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH = 64
SUPPLIER_VAT_NUMBER_MAX_LENGTH = 64
SUPPLIER_CURRENCY_MAX_LENGTH = 3
SUPPLIER_COUNTRY_MAX_LENGTH = 2
SUPPLIER_LANGUAGE_MAX_LENGTH = 10
SUPPLIER_TIMEZONE_MAX_LENGTH = 64
SUPPLIER_NOTES_MAX_LENGTH = 5000
SUPPLIER_DESCRIPTION_MAX_LENGTH = 2000
SUPPLIER_TAGS_MAX_COUNT = 50
SUPPLIER_TAG_MAX_LENGTH = 32
SUPPLIER_CUSTOM_FIELDS_MAX_COUNT = 100
SUPPLIER_CUSTOM_FIELD_KEY_MAX_LENGTH = 64
SUPPLIER_CUSTOM_FIELD_VALUE_MAX_LENGTH = 1000

SUPPLIER_CONTACT_NAME_MAX_LENGTH = 255
SUPPLIER_CONTACT_TITLE_MAX_LENGTH = 128
SUPPLIER_CONTACT_EMAIL_MAX_LENGTH = 254
SUPPLIER_CONTACT_PHONE_MAX_LENGTH = 32
SUPPLIER_CONTACT_MOBILE_MAX_LENGTH = 32
SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH = 128
SUPPLIER_CONTACT_NOTES_MAX_LENGTH = 2000

SUPPLIER_ADDRESS_LABEL_MAX_LENGTH = 128
SUPPLIER_ADDRESS_LINE_MAX_LENGTH = 255
SUPPLIER_ADDRESS_CITY_MAX_LENGTH = 128
SUPPLIER_ADDRESS_STATE_MAX_LENGTH = 128
SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH = 32
SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH = 2
SUPPLIER_ADDRESS_PHONE_MAX_LENGTH = 32

SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH = 255
SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH = 255
SUPPLIER_DOCUMENT_MIME_MAX_LENGTH = 128
SUPPLIER_DOCUMENT_MAX_SIZE_MB = 25
SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS = ("pdf", "png", "jpg", "jpeg", "webp", "doc", "docx", "xls", "xlsx", "csv", "txt")

SUPPLIER_CATEGORY_NAME_MAX_LENGTH = 128
SUPPLIER_CATEGORY_SLUG_MAX_LENGTH = 128
SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH = 1000

SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH = 255
SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH = 64
SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH = 255
SUPPLIER_BANK_NAME_MAX_LENGTH = 255
SUPPLIER_BANK_BRANCH_MAX_LENGTH = 255
SUPPLIER_BANK_SWIFT_MAX_LENGTH = 32
SUPPLIER_BANK_IBAN_MAX_LENGTH = 34
SUPPLIER_BANK_ROUTING_MAX_LENGTH = 32
SUPPLIER_BANK_CURRENCY_MAX_LENGTH = 3

SUPPLIER_NOTE_TITLE_MAX_LENGTH = 255
SUPPLIER_NOTE_BODY_MAX_LENGTH = 10000

SUPPLIER_DEFAULT_PAGE_SIZE = 25
SUPPLIER_MAX_PAGE_SIZE = 100
SUPPLIER_SEARCH_MIN_LENGTH = 2
SUPPLIER_EXPORT_MAX_ROWS = 50000
SUPPLIER_IMPORT_MAX_ROWS = 10000

SUPPLIER_DEFAULT_CURRENCY = "USD"
SUPPLIER_DEFAULT_COUNTRY = "US"
SUPPLIER_DEFAULT_TIMEZONE = "UTC"
SUPPLIER_DEFAULT_LANGUAGE = "en"
SUPPLIER_DEFAULT_PAYMENT_TERM = SupplierPaymentTerm.NET_30
SUPPLIER_DEFAULT_RISK_LEVEL = SupplierRiskLevel.LOW
SUPPLIER_DEFAULT_STATUS = SupplierStatus.DRAFT
SUPPLIER_DEFAULT_TYPE = SupplierType.OTHER
SUPPLIER_DOCUMENT_EXPIRY_WARNING_DAYS = 30
SUPPLIER_ARCHIVE_RETENTION_DAYS = 365
SUPPLIER_AUDIT_RETENTION_DAYS = 730
SUPPLIER_CODE_SEQUENCE_PADDING = 5
SUPPLIER_CODE_PREFIX = "SUP"

SUPPLIER_PROTECTED_FIELDS = frozenset({"id", "tenant_id", "created_at", "created_by", "updated_at", "updated_by", "is_deleted", "deleted_at", "deleted_by"})
SUPPLIER_SENSITIVE_FIELDS = frozenset({"tax_id", "vat_number", "registration_number", "bank_account_number", "bank_iban", "bank_swift", "bank_routing"})
SUPPLIER_SEARCHABLE_FIELDS = ("name", "legal_name", "code", "email", "phone", "tax_id", "website")
SUPPLIER_LOOKUP_FIELDS = ("id", "name", "code", "status", "type")
SUPPLIER_LIST_FIELDS = ("id", "name", "code", "status", "type", "risk_level", "email", "phone", "created_at", "updated_at")
SUPPLIER_EXPORT_FIELDS = ("id", "code", "name", "legal_name", "type", "status", "risk_level", "email", "phone", "website", "tax_id", "vat_number", "registration_number", "payment_term", "currency", "country", "created_at", "updated_at")
SUPPLIER_IMPORT_FIELDS = ("code", "name", "legal_name", "type", "status", "risk_level", "email", "phone", "website", "tax_id", "vat_number", "registration_number", "payment_term", "currency", "country")

SUPPLIER_ACTIVE_STATUSES = frozenset({SupplierStatus.ACTIVE})
SUPPLIER_INACTIVE_STATUSES = frozenset({SupplierStatus.INACTIVE, SupplierStatus.BLOCKED, SupplierStatus.ARCHIVED})
SUPPLIER_PURCHASABLE_STATUSES = frozenset({SupplierStatus.ACTIVE})
SUPPLIER_TERMINAL_STATUSES = frozenset({SupplierStatus.ARCHIVED})

SUPPLIER_STATUS_TRANSITIONS = {
    SupplierStatus.DRAFT: frozenset({SupplierStatus.ACTIVE, SupplierStatus.INACTIVE, SupplierStatus.ARCHIVED}),
    SupplierStatus.ACTIVE: frozenset({SupplierStatus.INACTIVE, SupplierStatus.BLOCKED, SupplierStatus.ARCHIVED}),
    SupplierStatus.INACTIVE: frozenset({SupplierStatus.ACTIVE, SupplierStatus.BLOCKED, SupplierStatus.ARCHIVED}),
    SupplierStatus.BLOCKED: frozenset({SupplierStatus.ACTIVE, SupplierStatus.ARCHIVED}),
    SupplierStatus.ARCHIVED: frozenset(),
}

SUPPLIER_DOCUMENT_STATUS_TRANSITIONS = {
    SupplierDocumentStatus.PENDING: frozenset({SupplierDocumentStatus.APPROVED, SupplierDocumentStatus.REJECTED}),
    SupplierDocumentStatus.APPROVED: frozenset({SupplierDocumentStatus.EXPIRED}),
    SupplierDocumentStatus.REJECTED: frozenset({SupplierDocumentStatus.PENDING}),
    SupplierDocumentStatus.EXPIRED: frozenset({SupplierDocumentStatus.PENDING}),
}

SUPPLIER_RISK_ESCALATION_ORDER = (SupplierRiskLevel.LOW, SupplierRiskLevel.MEDIUM, SupplierRiskLevel.HIGH, SupplierRiskLevel.CRITICAL)

SUPPLIER_CACHE_KEY_PREFIX = "suppliers"
SUPPLIER_CACHE_TTL_SECONDS = 300
SUPPLIER_LOOKUP_CACHE_TTL_SECONDS = 600

SUPPLIER_DOCUMENT_STORAGE_PATH = "suppliers/{tenant_id}/documents/{supplier_id}"
SUPPLIER_DOCUMENT_QUARANTINE_PATH = "suppliers/{tenant_id}/quarantine/{supplier_id}"
SUPPLIER_EXPORT_STORAGE_PATH = "suppliers/{tenant_id}/exports"
SUPPLIER_IMPORT_STORAGE_PATH = "suppliers/{tenant_id}/imports"

SUPPLIER_DEFAULT_SETTINGS = {
    SupplierSettingKey.REQUIRE_CODE: True,
    SupplierSettingKey.CODE_PREFIX: SUPPLIER_CODE_PREFIX,
    SupplierSettingKey.CODE_SEQUENCE_PADDING: SUPPLIER_CODE_SEQUENCE_PADDING,
    SupplierSettingKey.AUTO_GENERATE_CODE: False,
    SupplierSettingKey.REQUIRE_TAX_ID: False,
    SupplierSettingKey.REQUIRE_PRIMARY_CONTACT: True,
    SupplierSettingKey.REQUIRE_BILLING_ADDRESS: False,
    SupplierSettingKey.REQUIRE_APPROVED_DOCUMENTS: False,
    SupplierSettingKey.REQUIRE_BANK_VERIFICATION: False,
    SupplierSettingKey.ALLOW_DUPLICATE_NAMES: False,
    SupplierSettingKey.ALLOW_MULTIPLE_PRIMARY_CONTACTS: False,
    SupplierSettingKey.ALLOW_SELF_REACTIVATION: True,
    SupplierSettingKey.DEFAULT_PAYMENT_TERM: SUPPLIER_DEFAULT_PAYMENT_TERM,
    SupplierSettingKey.DEFAULT_CURRENCY: SUPPLIER_DEFAULT_CURRENCY,
    SupplierSettingKey.DEFAULT_RISK_LEVEL: SUPPLIER_DEFAULT_RISK_LEVEL,
    SupplierSettingKey.DEFAULT_COUNTRY: SUPPLIER_DEFAULT_COUNTRY,
    SupplierSettingKey.DOCUMENT_EXPIRY_WARNING_DAYS: SUPPLIER_DOCUMENT_EXPIRY_WARNING_DAYS,
    SupplierSettingKey.DOCUMENT_MAX_SIZE_MB: SUPPLIER_DOCUMENT_MAX_SIZE_MB,
    SupplierSettingKey.DOCUMENT_ALLOWED_EXTENSIONS: SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS,
    SupplierSettingKey.BANK_ACCOUNT_REQUIRES_VERIFICATION: False,
    SupplierSettingKey.BLOCKED_SUPPLIERS_BLOCK_PROCUREMENT: True,
    SupplierSettingKey.ARCHIVE_RETENTION_DAYS: SUPPLIER_ARCHIVE_RETENTION_DAYS,
    SupplierSettingKey.AUDIT_RETENTION_DAYS: SUPPLIER_AUDIT_RETENTION_DAYS,
    SupplierSettingKey.ENABLE_SUPPLIER_PORTAL: False,
    SupplierSettingKey.ENABLE_RISK_SCORING: False,
    SupplierSettingKey.ENABLE_PERFORMANCE_TRACKING: False,
}

SUPPLIER_DEFAULT_QUOTAS = {
    SupplierQuotaKey.MAX_SUPPLIERS: 1000,
    SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER: 20,
    SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER: 10,
    SupplierQuotaKey.MAX_DOCUMENTS_PER_SUPPLIER: 50,
    SupplierQuotaKey.MAX_BANK_ACCOUNTS_PER_SUPPLIER: 5,
    SupplierQuotaKey.MAX_CATEGORIES: 100,
    SupplierQuotaKey.MAX_NOTES_PER_SUPPLIER: 200,
    SupplierQuotaKey.MAX_STORAGE_MB: 500,
}

ISO_4217_CURRENCIES = frozenset({
    "AED","AFN","ALL","AMD","ANG","AOA","ARS","AUD","AWG","AZN","BAM","BBD","BDT","BGN","BHD",
    "BIF","BMD","BND","BOB","BOV","BRL","BSD","BTN","BWP","BYN","BZD","CAD","CDF","CHE","CHF",
    "CHW","CLF","CLP","CNY","COP","COU","CRC","CUC","CUP","CVE","CZK","DJF","DKK","DOP","DZD",
    "EGP","ERN","ETB","EUR","FJD","FKP","GBP","GEL","GHS","GIP","GMD","GNF","GTQ","GYD","HKD",
    "HNL","HRK","HTG","HUF","IDR","ILS","INR","IQD","IRR","ISK","JMD","JOD","JPY","KES","KGS",
    "KHR","KMF","KPW","KRW","KWD","KYD","KZT","LAK","LBP","LKR","LRD","LSL","LYD","MAD","MDL",
    "MGA","MKD","MMK","MNT","MOP","MRU","MUR","MVR","MWK","MXN","MXV","MYR","MZN","NAD","NGN",
    "NIO","NOK","NPR","NZD","OMR","PAB","PEN","PGK","PHP","PKR","PLN","PYG","QAR","RON","RSD",
    "RUB","RWF","SAR","SBD","SCR","SDG","SEK","SGD","SHP","SLE","SOS","SRD","SSP","STN","SVC",
    "SYP","SZL","THB","TJS","TMT","TND","TOP","TRY","TTD","TWD","TZS","UAH","UGX","USD","USN",
    "UYI","UYU","UYW","UZS","VED","VES","VND","VUV","WST","XAF","XAG","XAU","XBA","XBB","XBC",
    "XBD","XCD","XDR","XOF","XPD","XPF","XPT","XSU","XTS","XUA","XXX","YER","ZAR","ZMW","ZWL",
})