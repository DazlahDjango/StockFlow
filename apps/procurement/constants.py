from django.db import models


class PurchaseRequestStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SUBMITTED = "submitted", "Submitted"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    CANCELLED = "cancelled", "Cancelled"
    CONVERTED = "converted", "Converted to Order"
    CLOSED = "closed", "Closed"


class PurchaseOrderStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SUBMITTED = "submitted", "Submitted"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    PARTIALLY_RECEIVED = "partially_received", "Partially Received"
    FULLY_RECEIVED = "fully_received", "Fully Received"
    CLOSED = "closed", "Closed"
    CANCELLED = "cancelled", "Cancelled"


class PurchaseOrderPriority(models.TextChoices):
    LOW = "low", "Low"
    NORMAL = "normal", "Normal"
    HIGH = "high", "High"
    URGENT = "urgent", "Urgent"


class GoodsReceiptStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    POSTED = "posted", "Posted"
    PARTIALLY_POSTED = "partially_posted", "Partially Posted"
    CANCELLED = "cancelled", "Cancelled"
    REVERSED = "reversed", "Reversed"


class ApprovalStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    ESCALATED = "escalated", "Escalated"
    WITHDRAWN = "withdrawn", "Withdrawn"
    EXPIRED = "expired", "Expired"


class ApprovalDecision(models.TextChoices):
    APPROVE = "approve", "Approve"
    REJECT = "reject", "Reject"
    ESCALATE = "escalate", "Escalate"
    WITHDRAW = "withdraw", "Withdraw"


class ApprovalTargetType(models.TextChoices):
    PURCHASE_REQUEST = "purchase_request", "Purchase Request"
    PURCHASE_ORDER = "purchase_order", "Purchase Order"


class ApprovalPolicyScope(models.TextChoices):
    TENANT = "tenant", "Tenant"
    WAREHOUSE = "warehouse", "Warehouse"
    CATEGORY = "category", "Product Category"
    SUPPLIER = "supplier", "Supplier"


class ReceiptLineStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    POSTED = "posted", "Posted"
    CANCELLED = "cancelled", "Cancelled"
    REVERSED = "reversed", "Reversed"


class SequenceScope(models.TextChoices):
    PURCHASE_REQUEST = "purchase_request", "Purchase Request"
    PURCHASE_ORDER = "purchase_order", "Purchase Order"
    GOODS_RECEIPT = "goods_receipt", "Goods Receipt"


class SequenceResetPolicy(models.TextChoices):
    NEVER = "never", "Never"
    YEARLY = "yearly", "Yearly"
    MONTHLY = "monthly", "Monthly"
    DAILY = "daily", "Daily"


class SupplierOrderReferenceStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    FULFILLED = "fulfilled", "Fulfilled"
    CANCELLED = "cancelled", "Cancelled"


class CurrencySource(models.TextChoices):
    TENANT_DEFAULT = "tenant_default", "Tenant Default"
    SUPPLIER_DEFAULT = "supplier_default", "Supplier Default"
    ORDER_OVERRIDE = "order_override", "Order Override"


class ProcurementPermission(models.TextChoices):
    REQUEST_VIEW = "procurement.request.view", "View Purchase Request"
    REQUEST_CREATE = "procurement.request.create", "Create Purchase Request"
    REQUEST_EDIT = "procurement.request.edit", "Edit Purchase Request"
    REQUEST_SUBMIT = "procurement.request.submit", "Submit Purchase Request"
    REQUEST_CANCEL = "procurement.request.cancel", "Cancel Purchase Request"
    REQUEST_APPROVE = "procurement.request.approve", "Approve Purchase Request"
    REQUEST_CONVERT = "procurement.request.convert", "Convert Purchase Request"
    ORDER_VIEW = "procurement.order.view", "View Purchase Order"
    ORDER_CREATE = "procurement.order.create", "Create Purchase Order"
    ORDER_EDIT = "procurement.order.edit", "Edit Purchase Order"
    ORDER_SUBMIT = "procurement.order.submit", "Submit Purchase Order"
    ORDER_APPROVE = "procurement.order.approve", "Approve Purchase Order"
    ORDER_REJECT = "procurement.order.reject", "Reject Purchase Order"
    ORDER_CANCEL = "procurement.order.cancel", "Cancel Purchase Order"
    ORDER_CLOSE = "procurement.order.close", "Close Purchase Order"
    ORDER_EXPORT = "procurement.order.export", "Export Purchase Orders"
    RECEIPT_VIEW = "procurement.receipt.view", "View Goods Receipt"
    RECEIPT_CREATE = "procurement.receipt.create", "Create Goods Receipt"
    RECEIPT_EDIT = "procurement.receipt.edit", "Edit Goods Receipt"
    RECEIPT_POST = "procurement.receipt.post", "Post Goods Receipt"
    RECEIPT_CANCEL = "procurement.receipt.cancel", "Cancel Goods Receipt"
    RECEIPT_REVERSE = "procurement.receipt.reverse", "Reverse Goods Receipt"
    APPROVAL_VIEW = "procurement.approval.view", "View Approvals"
    APPROVAL_ACT = "procurement.approval.act", "Act on Approvals"
    APPROVAL_CONFIGURE = "procurement.approval.configure", "Configure Approval Policies"
    SEQUENCE_VIEW = "procurement.sequence.view", "View Sequences"
    SEQUENCE_CONFIGURE = "procurement.sequence.configure", "Configure Sequences"
    SETTINGS_VIEW = "procurement.settings.view", "View Procurement Settings"
    SETTINGS_CONFIGURE = "procurement.settings.configure", "Configure Procurement Settings"


class ProcurementEvent(models.TextChoices):
    REQUEST_CREATED = "request.created", "Request Created"
    REQUEST_UPDATED = "request.updated", "Request Updated"
    REQUEST_SUBMITTED = "request.submitted", "Request Submitted"
    REQUEST_APPROVED = "request.approved", "Request Approved"
    REQUEST_REJECTED = "request.rejected", "Request Rejected"
    REQUEST_CANCELLED = "request.cancelled", "Request Cancelled"
    REQUEST_CONVERTED = "request.converted", "Request Converted"
    ORDER_CREATED = "order.created", "Order Created"
    ORDER_UPDATED = "order.updated", "Order Updated"
    ORDER_SUBMITTED = "order.submitted", "Order Submitted"
    ORDER_APPROVED = "order.approved", "Order Approved"
    ORDER_REJECTED = "order.rejected", "Order Rejected"
    ORDER_CANCELLED = "order.cancelled", "Order Cancelled"
    ORDER_CLOSED = "order.closed", "Order Closed"
    RECEIPT_CREATED = "receipt.created", "Receipt Created"
    RECEIPT_POSTED = "receipt.posted", "Receipt Posted"
    RECEIPT_CANCELLED = "receipt.cancelled", "Receipt Cancelled"
    RECEIPT_REVERSED = "receipt.reversed", "Receipt Reversed"
    APPROVAL_REQUESTED = "approval.requested", "Approval Requested"
    APPROVAL_DECIDED = "approval.decided", "Approval Decided"
    APPROVAL_ESCALATED = "approval.escalated", "Approval Escalated"
    APPROVAL_WITHDRAWN = "approval.withdrawn", "Approval Withdrawn"
    SEQUENCE_ISSUED = "sequence.issued", "Sequence Issued"
    SEQUENCE_RESET = "sequence.reset", "Sequence Reset"
    ORDER_PARTIALLY_RECEIVED = "order.partially_received", "Order Partially Received"
    ORDER_FULLY_RECEIVED = "order.fully_received", "Order Fully Received"
    RECEIPT_UPDATED = "receipt.updated", "Receipt Updated"
    SEQUENCE_ENABLED = "sequence.enabled", "Sequence Enabled"
    SEQUENCE_DISABLED = "sequence.disabled", "Sequence Disabled"


class ProcurementSettingKey(models.TextChoices):
    REQUIRE_REQUEST_APPROVAL = "require_request_approval", "Require Request Approval"
    REQUIRE_ORDER_APPROVAL = "require_order_approval", "Require Order Approval"
    ALLOW_PARTIAL_RECEIPTS = "allow_partial_receipts", "Allow Partial Receipts"
    ALLOW_OVER_RECEIPT = "allow_over_receipt", "Allow Over Receipt"
    OVER_RECEIPT_TOLERANCE_PERCENT = "over_receipt_tolerance_percent", "Over Receipt Tolerance Percent"
    DEFAULT_CURRENCY = "default_currency", "Default Currency"
    DEFAULT_PAYMENT_TERMS_DAYS = "default_payment_terms_days", "Default Payment Terms Days"
    APPROVAL_ESCALATION_HOURS = "approval_escalation_hours", "Approval Escalation Hours"
    RECEIPT_NUMBER_PREFIX = "receipt_number_prefix", "Receipt Number Prefix"
    ORDER_NUMBER_PREFIX = "order_number_prefix", "Order Number Prefix"
    REQUEST_NUMBER_PREFIX = "request_number_prefix", "Request Number Prefix"
    AUTO_CLOSE_ON_FULL_RECEIPT = "auto_close_on_full_receipt", "Auto Close On Full Receipt"
    ALLOW_REQUEST_CONVERSION = "allow_request_conversion", "Allow Request Conversion"
    REQUIRE_SUPPLIER_ON_ORDER = "require_supplier_on_order", "Require Supplier On Order"
    REQUIRE_WAREHOUSE_ON_RECEIPT = "require_warehouse_on_receipt", "Require Warehouse On Receipt"
    INVENTORY_POSTING_ENABLED = "inventory_posting_enabled", "Inventory Posting Enabled"


PURCHASE_REQUEST_NUMBER_MAX_LENGTH = 64
PURCHASE_ORDER_NUMBER_MAX_LENGTH = 64
GOODS_RECEIPT_NUMBER_MAX_LENGTH = 64
SUPPLIER_REFERENCE_MAX_LENGTH = 128
SEQUENCE_PREFIX_MAX_LENGTH = 16
SEQUENCE_PADDING_MAX = 12
SEQUENCE_PADDING_MIN = 1
SEQUENCE_STEP_MIN = 1
CURRENCY_CODE_LENGTH = 3
CURRENCY_CODE_MAX_LENGTH = 8
APPROVAL_NOTE_MAX_LENGTH = 2000
ORDER_NOTE_MAX_LENGTH = 4000
RECEIPT_NOTE_MAX_LENGTH = 4000
CANCELLATION_REASON_MAX_LENGTH = 2000
REJECTION_REASON_MAX_LENGTH = 2000
REVERSAL_REASON_MAX_LENGTH = 2000
REFERENCE_MAX_LENGTH = 128
EXTERNAL_REFERENCE_MAX_LENGTH = 128
TRACKING_NUMBER_MAX_LENGTH = 128
SUPPLIER_CONTACT_MAX_LENGTH = 255
SUPPLIER_EMAIL_MAX_LENGTH = 254
SUPPLIER_PHONE_MAX_LENGTH = 32
SUPPLIER_ADDRESS_MAX_LENGTH = 1000
WAREHOUSE_REFERENCE_MAX_LENGTH = 64
PRODUCT_SKU_MAX_LENGTH = 64
UNIT_OF_MEASURE_MAX_LENGTH = 32
LINE_NOTE_MAX_LENGTH = 1000
APPROVAL_CHAIN_MAX_STEPS = 10
APPROVAL_STEP_ORDER_MIN = 1
ORDER_LINE_QUANTITY_MIN = 0
ORDER_LINE_UNIT_PRICE_MIN = 0
ORDER_LINE_DISCOUNT_PERCENT_MIN = 0
ORDER_LINE_DISCOUNT_PERCENT_MAX = 100
ORDER_LINE_TAX_PERCENT_MIN = 0
ORDER_LINE_TAX_PERCENT_MAX = 100
RECEIPT_LINE_QUANTITY_MIN = 0
APPROVAL_ESCALATION_HOURS_DEFAULT = 24
APPROVAL_ESCALATION_HOURS_MAX = 720
DEFAULT_PAYMENT_TERMS_DAYS_MAX = 365
OVER_RECEIPT_TOLERANCE_PERCENT_MAX = 100
OUTSTANDING_QUANTITY_DECIMAL_PLACES = 4
ORDER_LINE_QUANTITY_DECIMAL_PLACES = 4
UNIT_PRICE_DECIMAL_PLACES = 4
LINE_TOTAL_DECIMAL_PLACES = 4
ORDER_TOTAL_DECIMAL_PLACES = 4
QUANTITY_MAX_DIGITS = 18
UNIT_PRICE_MAX_DIGITS = 18
LINE_TOTAL_MAX_DIGITS = 20
ORDER_TOTAL_MAX_DIGITS = 20