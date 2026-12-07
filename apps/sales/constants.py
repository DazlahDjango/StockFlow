# apps/sales/constants.py

from django.db import models


class SalesOrderStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    APPROVED = "approved", "Approved"
    CONFIRMED = "confirmed", "Confirmed"
    PARTIALLY_RESERVED = "partially_reserved", "Partially Reserved"
    RESERVED = "reserved", "Reserved"
    PARTIALLY_FULFILLED = "partially_fulfilled", "Partially Fulfilled"
    FULFILLED = "fulfilled", "Fulfilled"
    PARTIALLY_DISPATCHED = "partially_dispatched", "Partially Dispatched"
    DISPATCHED = "dispatched", "Dispatched"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    RETURNED = "returned", "Returned"
    PARTIALLY_RETURNED = "partially_returned", "Partially Returned"
    ON_HOLD = "on_hold", "On Hold"
    EXPIRED = "expired", "Expired"


class SalesOrderPriority(models.TextChoices):
    LOW = "low", "Low"
    NORMAL = "normal", "Normal"
    HIGH = "high", "High"
    URGENT = "urgent", "Urgent"


class SalesOrderSource(models.TextChoices):
    MANUAL = "manual", "Manual"
    API = "api", "API"
    IMPORT = "import", "Import"
    QUOTATION = "quotation", "Quotation Conversion"
    REPEAT = "repeat", "Repeat Order"


class SalesOrderLineStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    RESERVED = "reserved", "Reserved"
    PARTIALLY_RESERVED = "partially_reserved", "Partially Reserved"
    PICKED = "picked", "Picked"
    PACKED = "packed", "Packed"
    DISPATCHED = "dispatched", "Dispatched"
    CANCELLED = "cancelled", "Cancelled"
    RETURNED = "returned", "Returned"
    BACKORDERED = "backordered", "Backordered"


class ReservationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    PARTIALLY_CONSUMED = "partially_consumed", "Partially Consumed"
    CONSUMED = "consumed", "Consumed"
    RELEASED = "released", "Released"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"


class ReservationPolicy(models.TextChoices):
    NONE = "none", "None"
    ON_CONFIRM = "on_confirm", "Reserve on Confirm"
    ON_APPROVAL = "on_approval", "Reserve on Approval"
    ON_CREATION = "on_creation", "Reserve on Creation"
    MANUAL = "manual", "Manual Reservation"


class FulfilmentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PICKING = "picking", "Picking"
    PICKED = "picked", "Picked"
    PACKING = "packing", "Packing"
    PACKED = "packed", "Packed"
    READY_FOR_DISPATCH = "ready_for_dispatch", "Ready for Dispatch"
    DISPATCHED = "dispatched", "Dispatched"
    CANCELLED = "cancelled", "Cancelled"
    FAILED = "failed", "Failed"


class DispatchStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    READY = "ready", "Ready"
    IN_TRANSIT = "in_transit", "In Transit"
    DELIVERED = "delivered", "Delivered"
    FAILED = "failed", "Failed"
    RETURNED = "returned", "Returned"
    CANCELLED = "cancelled", "Cancelled"


class CancellationReason(models.TextChoices):
    CUSTOMER_REQUEST = "customer_request", "Customer Request"
    OUT_OF_STOCK = "out_of_stock", "Out of Stock"
    PAYMENT_FAILED = "payment_failed", "Payment Failed"
    PRICING_ERROR = "pricing_error", "Pricing Error"
    DUPLICATE_ORDER = "duplicate_order", "Duplicate Order"
    FRAUD_SUSPECTED = "fraud_suspected", "Fraud Suspected"
    POLICY_VIOLATION = "policy_violation", "Policy Violation"
    OTHER = "other", "Other"


class CancellationStatus(models.TextChoices):
    REQUESTED = "requested", "Requested"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    COMPLETED = "completed", "Completed"


class ReturnStatus(models.TextChoices):
    REQUESTED = "requested", "Requested"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    RECEIVING = "receiving", "Receiving"
    RECEIVED = "received", "Received"
    INSPECTING = "inspecting", "Inspecting"
    RESTOCKED = "restocked", "Restocked"
    WRITTEN_OFF = "written_off", "Written Off"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class ReturnReason(models.TextChoices):
    DAMAGED = "damaged", "Damaged"
    DEFECTIVE = "defective", "Defective"
    WRONG_ITEM = "wrong_item", "Wrong Item"
    NOT_AS_DESCRIBED = "not_as_described", "Not as Described"
    CUSTOMER_CHANGED_MIND = "customer_changed_mind", "Customer Changed Mind"
    LATE_DELIVERY = "late_delivery", "Late Delivery"
    QUALITY_ISSUE = "quality_issue", "Quality Issue"
    OVER_SHIPPED = "over_shipped", "Over Shipped"
    OTHER = "other", "Other"


class ReturnDisposition(models.TextChoices):
    RESTOCK = "restock", "Restock"
    QUARANTINE = "quarantine", "Quarantine"
    SCRAP = "scrap", "Scrap"
    RETURN_TO_SUPPLIER = "return_to_supplier", "Return to Supplier"
    REPAIR = "repair", "Repair"
    PENDING_INSPECTION = "pending_inspection", "Pending Inspection"


class CustomerStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    SUSPENDED = "suspended", "Suspended"
    BLACKLISTED = "blacklisted", "Blacklisted"
    PROSPECT = "prospect", "Prospect"


class CustomerType(models.TextChoices):
    INDIVIDUAL = "individual", "Individual"
    BUSINESS = "business", "Business"
    GOVERNMENT = "government", "Government"
    NON_PROFIT = "non_profit", "Non Profit"


class CustomerTier(models.TextChoices):
    STANDARD = "standard", "Standard"
    SILVER = "silver", "Silver"
    GOLD = "gold", "Gold"
    PLATINUM = "platinum", "Platinum"
    VIP = "vip", "VIP"


class ContactType(models.TextChoices):
    PRIMARY = "primary", "Primary"
    BILLING = "billing", "Billing"
    SHIPPING = "shipping", "Shipping"
    TECHNICAL = "technical", "Technical"
    GENERAL = "general", "General"
    EMERGENCY = "emergency", "Emergency"


class SalesNoteType(models.TextChoices):
    INTERNAL = "internal", "Internal"
    CUSTOMER_FACING = "customer_facing", "Customer Facing"
    SYSTEM = "system", "System"
    FOLLOW_UP = "follow_up", "Follow Up"


class SalesNoteVisibility(models.TextChoices):
    PRIVATE = "private", "Private"
    TEAM = "team", "Team"
    TENANT = "tenant", "Tenant"


class AddressType(models.TextChoices):
    BILLING = "billing", "Billing"
    SHIPPING = "shipping", "Shipping"
    BOTH = "both", "Both"


class PaymentTerms(models.TextChoices):
    PREPAID = "prepaid", "Prepaid"
    DUE_ON_RECEIPT = "due_on_receipt", "Due on Receipt"
    NET_7 = "net_7", "Net 7"
    NET_15 = "net_15", "Net 15"
    NET_30 = "net_30", "Net 30"
    NET_45 = "net_45", "Net 45"
    NET_60 = "net_60", "Net 60"
    NET_90 = "net_90", "Net 90"
    CUSTOM = "custom", "Custom"


class ShippingMethod(models.TextChoices):
    PICKUP = "pickup", "Pickup"
    STANDARD = "standard", "Standard"
    EXPRESS = "express", "Express"
    OVERNIGHT = "overnight", "Overnight"
    FREIGHT = "freight", "Freight"
    COURIER = "courier", "Courier"
    CUSTOM = "custom", "Custom"


class DiscountType(models.TextChoices):
    NONE = "none", "None"
    PERCENTAGE = "percentage", "Percentage"
    FIXED_AMOUNT = "fixed_amount", "Fixed Amount"
    TIERED = "tiered", "Tiered"


class TaxMode(models.TextChoices):
    EXCLUSIVE = "exclusive", "Exclusive"
    INCLUSIVE = "inclusive", "Inclusive"
    NONE = "none", "None"


class ApprovalStatus(models.TextChoices):
    NOT_REQUIRED = "not_required", "Not Required"
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    ESCALATED = "escalated", "Escalated"


class ApprovalAction(models.TextChoices):
    SUBMIT = "submit", "Submit"
    APPROVE = "approve", "Approve"
    REJECT = "reject", "Reject"
    ESCALATE = "escalate", "Escalate"
    WITHDRAW = "withdraw", "Withdraw"


class SalesEventType(models.TextChoices):
    ORDER_CREATED = "order_created", "Order Created"
    ORDER_UPDATED = "order_updated", "Order Updated"
    ORDER_SUBMITTED = "order_submitted", "Order Submitted"
    ORDER_APPROVED = "order_approved", "Order Approved"
    ORDER_REJECTED = "order_rejected", "Order Rejected"
    ORDER_CONFIRMED = "order_confirmed", "Order Confirmed"
    ORDER_ON_HOLD = "order_on_hold", "Order On Hold"
    ORDER_RELEASED = "order_released", "Order Released"
    ORDER_CANCELLED = "order_cancelled", "Order Cancelled"
    ORDER_EXPIRED = "order_expired", "Order Expired"
    RESERVATION_CREATED = "reservation_created", "Reservation Created"
    RESERVATION_RELEASED = "reservation_released", "Reservation Released"
    RESERVATION_EXPIRED = "reservation_expired", "Reservation Expired"
    FULFILMENT_STARTED = "fulfilment_started", "Fulfilment Started"
    FULFILMENT_PICKED = "fulfilment_picked", "Fulfilment Picked"
    FULFILMENT_PACKED = "fulfilment_packed", "Fulfilment Packed"
    DISPATCH_CREATED = "dispatch_created", "Dispatch Created"
    DISPATCH_IN_TRANSIT = "dispatch_in_transit", "Dispatch In Transit"
    DISPATCH_DELIVERED = "dispatch_delivered", "Dispatch Delivered"
    DISPATCH_FAILED = "dispatch_failed", "Dispatch Failed"
    RETURN_REQUESTED = "return_requested", "Return Requested"
    RETURN_APPROVED = "return_approved", "Return Approved"
    RETURN_REJECTED = "return_rejected", "Return Rejected"
    RETURN_RECEIVED = "return_received", "Return Received"
    RETURN_RESTOCKED = "return_restocked", "Return Restocked"
    RETURN_WRITTEN_OFF = "return_written_off", "Return Written Off"
    STOCK_ISSUED = "stock_issued", "Stock Issued"
    STOCK_RESTORED = "stock_restored", "Stock Restored"


class SalesConfigKey(models.TextChoices):
    RESERVATION_POLICY = "reservation_policy", "Reservation Policy"
    RESERVATION_TTL_HOURS = "reservation_ttl_hours", "Reservation TTL Hours"
    APPROVAL_THRESHOLD = "approval_threshold", "Approval Threshold"
    APPROVAL_REQUIRED = "approval_required", "Approval Required"
    AUTO_CONFIRM = "auto_confirm", "Auto Confirm"
    AUTO_RESERVE = "auto_reserve", "Auto Reserve"
    ALLOW_BACKORDER = "allow_backorder", "Allow Backorder"
    ALLOW_PARTIAL_FULFILMENT = "allow_partial_fulfilment", "Allow Partial Fulfilment"
    ALLOW_PARTIAL_DISPATCH = "allow_partial_dispatch", "Allow Partial Dispatch"
    RETURN_WINDOW_DAYS = "return_window_days", "Return Window Days"
    RETURN_REQUIRES_APPROVAL = "return_requires_approval", "Return Requires Approval"
    DEFAULT_PAYMENT_TERMS = "default_payment_terms", "Default Payment Terms"
    DEFAULT_SHIPPING_METHOD = "default_shipping_method", "Default Shipping Method"
    DEFAULT_TAX_MODE = "default_tax_mode", "Default Tax Mode"
    DEFAULT_DISCOUNT_TYPE = "default_discount_type", "Default Discount Type"
    MAX_ORDER_LINES = "max_order_lines", "Max Order Lines"
    MAX_ORDER_QUANTITY = "max_order_quantity", "Max Order Quantity"
    REQUIRE_CUSTOMER = "require_customer", "Require Customer"
    REQUIRE_WAREHOUSE = "require_warehouse", "Require Warehouse"
    REQUIRE_SHIPPING_ADDRESS = "require_shipping_address", "Require Shipping Address"
    ALLOW_MANUAL_DISCOUNT = "allow_manual_discount", "Allow Manual Discount"
    MAX_MANUAL_DISCOUNT_PERCENT = "max_manual_discount_percent", "Max Manual Discount Percent"
    LOW_STOCK_WARN = "low_stock_warn", "Low Stock Warning"
    ORDER_NUMBER_PREFIX = "order_number_prefix", "Order Number Prefix"
    ORDER_NUMBER_FORMAT = "order_number_format", "Order Number Format"
    RETURN_NUMBER_PREFIX = "return_number_prefix", "Return Number Prefix"
    DISPATCH_NUMBER_PREFIX = "dispatch_number_prefix", "Dispatch Number Prefix"
    CUSTOMER_NUMBER_PREFIX = "customer_number_prefix", "Customer Number Prefix"
    ALLOW_NEGATIVE_STOCK = "allow_negative_stock", "Allow Negative Stock"
    PRICE_OVERRIDE_ALLOWED = "price_override_allowed", "Price Override Allowed"
    PRICE_OVERRIDE_ROLES = "price_override_roles", "Price Override Roles"
    NOTIFICATION_CHANNELS = "notification_channels", "Notification Channels"


class SalesPermission(models.TextChoices):
    ORDER_VIEW = "sales.order.view", "View Sales Order"
    ORDER_CREATE = "sales.order.create", "Create Sales Order"
    ORDER_EDIT = "sales.order.edit", "Edit Sales Order"
    ORDER_DELETE = "sales.order.delete", "Delete Sales Order"
    ORDER_SUBMIT = "sales.order.submit", "Submit Sales Order"
    ORDER_APPROVE = "sales.order.approve", "Approve Sales Order"
    ORDER_REJECT = "sales.order.reject", "Reject Sales Order"
    ORDER_CONFIRM = "sales.order.confirm", "Confirm Sales Order"
    ORDER_CANCEL = "sales.order.cancel", "Cancel Sales Order"
    ORDER_HOLD = "sales.order.hold", "Hold Sales Order"
    ORDER_RELEASE = "sales.order.release", "Release Sales Order"
    ORDER_EXPORT = "sales.order.export", "Export Sales Orders"
    ORDER_PRICE_OVERRIDE = "sales.order.price_override", "Override Sales Order Price"
    ORDER_DISCOUNT_OVERRIDE = "sales.order.discount_override", "Override Sales Order Discount"
    RESERVATION_VIEW = "sales.reservation.view", "View Reservation"
    RESERVATION_CREATE = "sales.reservation.create", "Create Reservation"
    RESERVATION_RELEASE = "sales.reservation.release", "Release Reservation"
    FULFILMENT_VIEW = "sales.fulfilment.view", "View Fulfilment"
    FULFILMENT_PICK = "sales.fulfilment.pick", "Pick Fulfilment"
    FULFILMENT_PACK = "sales.fulfilment.pack", "Pack Fulfilment"
    DISPATCH_VIEW = "sales.dispatch.view", "View Dispatch"
    DISPATCH_CREATE = "sales.dispatch.create", "Create Dispatch"
    DISPATCH_CONFIRM = "sales.dispatch.confirm", "Confirm Dispatch"
    DISPATCH_CANCEL = "sales.dispatch.cancel", "Cancel Dispatch"
    RETURN_VIEW = "sales.return.view", "View Return"
    RETURN_REQUEST = "sales.return.request", "Request Return"
    RETURN_APPROVE = "sales.return.approve", "Approve Return"
    RETURN_REJECT = "sales.return.reject", "Reject Return"
    RETURN_RECEIVE = "sales.return.receive", "Receive Return"
    RETURN_RESTOCK = "sales.return.restock", "Restock Return"
    RETURN_WRITE_OFF = "sales.return.write_off", "Write Off Return"
    CUSTOMER_VIEW = "sales.customer.view", "View Customer"
    CUSTOMER_CREATE = "sales.customer.create", "Create Customer"
    CUSTOMER_EDIT = "sales.customer.edit", "Edit Customer"
    CUSTOMER_DELETE = "sales.customer.delete", "Delete Customer"
    CUSTOMER_BLACKLIST = "sales.customer.blacklist", "Blacklist Customer"
    CUSTOMER_EXPORT = "sales.customer.export", "Export Customers"
    POLICY_VIEW = "sales.policy.view", "View Sales Policy"
    POLICY_EDIT = "sales.policy.edit", "Edit Sales Policy"
    NOTE_VIEW = "sales.note.view", "View Sales Note"
    NOTE_CREATE = "sales.note.create", "Create Sales Note"
    NOTE_EDIT = "sales.note.edit", "Edit Sales Note"
    NOTE_DELETE = "sales.note.delete", "Delete Sales Note"
    REPORT_VIEW = "sales.report.view", "View Sales Reports"
    REPORT_EXPORT = "sales.report.export", "Export Sales Reports"


SALES_ORDER_NUMBER_MAX_LENGTH = 64
SALES_RETURN_NUMBER_MAX_LENGTH = 64
SALES_DISPATCH_NUMBER_MAX_LENGTH = 64
SALES_CUSTOMER_NUMBER_MAX_LENGTH = 64
SALES_REFERENCE_MAX_LENGTH = 128
SALES_EXTERNAL_REFERENCE_MAX_LENGTH = 128
SALES_NOTES_MAX_LENGTH = 2000
SALES_REASON_MAX_LENGTH = 500
SALES_SKU_MAX_LENGTH = 128
SALES_CURRENCY_CODE_LENGTH = 3
SALES_COUNTRY_CODE_LENGTH = 2
SALES_PHONE_MAX_LENGTH = 32
SALES_EMAIL_MAX_LENGTH = 254
SALES_URL_MAX_LENGTH = 500
SALES_TRACKING_NUMBER_MAX_LENGTH = 128
SALES_CARRIER_MAX_LENGTH = 128
SALES_ADDRESS_LINE_MAX_LENGTH = 255
SALES_CITY_MAX_LENGTH = 128
SALES_STATE_MAX_LENGTH = 128
SALES_POSTAL_CODE_MAX_LENGTH = 32
SALES_CONTACT_NAME_MAX_LENGTH = 128
SALES_CUSTOMER_NAME_MAX_LENGTH = 255
SALES_TAG_MAX_LENGTH = 64
SALES_MAX_TAGS = 20
SALES_ATTACHMENT_NAME_MAX_LENGTH = 255
SALES_METADATA_KEY_MAX_LENGTH = 64
SALES_IDEMPOTENCY_KEY_MAX_LENGTH = 128

SALES_DEFAULT_RESERVATION_TTL_HOURS = 24
SALES_DEFAULT_RETURN_WINDOW_DAYS = 30
SALES_DEFAULT_MAX_ORDER_LINES = 500
SALES_DEFAULT_MAX_ORDER_QUANTITY = 1000000
SALES_DEFAULT_MAX_MANUAL_DISCOUNT_PERCENT = 20
SALES_DEFAULT_ORDER_NUMBER_PREFIX = "SO"
SALES_DEFAULT_RETURN_NUMBER_PREFIX = "RT"
SALES_DEFAULT_DISPATCH_NUMBER_PREFIX = "DS"
SALES_DEFAULT_CUSTOMER_NUMBER_PREFIX = "CU"

SALES_QUANTITY_DECIMAL_PLACES = 3
SALES_MONEY_DECIMAL_PLACES = 2
SALES_TAX_RATE_DECIMAL_PLACES = 4
SALES_DISCOUNT_DECIMAL_PLACES = 2
SALES_EXCHANGE_RATE_DECIMAL_PLACES = 6

SALES_ORDER_CACHE_TTL_SECONDS = 300
SALES_AVAILABILITY_CACHE_TTL_SECONDS = 60
SALES_POLICY_CACHE_TTL_SECONDS = 600
SALES_CUSTOMER_CACHE_TTL_SECONDS = 300

SALES_EXPORT_MAX_ROWS = 50000
SALES_IMPORT_MAX_ROWS = 10000
SALES_BULK_ACTION_MAX_ITEMS = 200

SALES_APPROVAL_ESCALATION_HOURS = 48
SALES_RESERVATION_EXPIRY_BATCH_SIZE = 500
SALES_ORDER_EXPIRY_BATCH_SIZE = 500
SALES_TASK_MAX_RETRIES = 3
SALES_TASK_RETRY_DELAY_SECONDS = 60

SALES_AUDIT_TARGET_TYPE_ORDER = "sales_order"
SALES_AUDIT_TARGET_TYPE_ORDER_LINE = "sales_order_line"
SALES_AUDIT_TARGET_TYPE_RESERVATION = "sales_reservation"
SALES_AUDIT_TARGET_TYPE_FULFILMENT = "sales_fulfilment"
SALES_AUDIT_TARGET_TYPE_DISPATCH = "sales_dispatch"
SALES_AUDIT_TARGET_TYPE_CANCELLATION = "sales_cancellation"
SALES_AUDIT_TARGET_TYPE_RETURN = "sales_return"
SALES_AUDIT_TARGET_TYPE_RETURN_LINE = "sales_return_line"
SALES_AUDIT_TARGET_TYPE_CUSTOMER = "sales_customer"
SALES_AUDIT_TARGET_TYPE_CUSTOMER_CONTACT = "sales_customer_contact"
SALES_AUDIT_TARGET_TYPE_POLICY = "sales_policy"
SALES_AUDIT_TARGET_TYPE_NOTE = "sales_note"

SALES_IDEMPOTENCY_HEADER = "Idempotency-Key"
SALES_IDEMPOTENCY_TTL_SECONDS = 86400
SALES_VERSION_HEADER = "X-Sales-Version"
SALES_CORRELATION_HEADER = "X-Correlation-ID"