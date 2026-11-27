from django.db import models

MOVEMENT_REFERENCE_MAX_LENGTH = 64
IDEMPOTENCY_KEY_MAX_LENGTH = 128
MOVEMENT_NOTE_MAX_LENGTH = 500
REASON_CODE_MAX_LENGTH = 32
REASON_LABEL_MAX_LENGTH = 128
QUANTITY_MAX_DIGITS = 18
QUANTITY_DECIMAL_PLACES = 4
IDEMPOTENCY_KEY_MIN_LENGTH = 16


class MovementDirection(models.TextChoices):
    IN = "in", "In"
    OUT = "out", "Out"
    NEUTRAL = "neutral", "Neutral"


class MovementType(models.TextChoices):
    RECEIPT = "receipt", "Receipt"
    ISSUE = "issue", "Issue"
    TRANSFER_OUT = "transfer_out", "Transfer Out"
    TRANSFER_IN = "transfer_in", "Transfer In"
    ADJUSTMENT_IN = "adjustment_in", "Adjustment In"
    ADJUSTMENT_OUT = "adjustment_out", "Adjustment Out"
    COUNT_VARIANCE = "count_variance", "Count Variance"
    RETURN_IN = "return_in", "Return In"
    RETURN_OUT = "return_out", "Return Out"
    REVERSAL = "reversal", "Reversal"


class TransferStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    IN_TRANSIT = "in_transit", "In Transit"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class AdjustmentStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    APPROVED = "approved", "Approved"
    POSTED = "posted", "Posted"
    REJECTED = "rejected", "Rejected"
    CANCELLED = "cancelled", "Cancelled"


class CountStatus(models.TextChoices):
    OPEN = "open", "Open"
    SUBMITTED = "submitted", "Submitted"
    REVIEWED = "reviewed", "Reviewed"
    POSTED = "posted", "Posted"
    CANCELLED = "cancelled", "Cancelled"


class ReservationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMMITTED = "committed", "Committed"
    RELEASED = "released", "Released"
    EXPIRED = "expired", "Expired"


class ReferenceType(models.TextChoices):
    PURCHASE_ORDER = "purchase_order", "Purchase Order"
    GOODS_RECEIPT = "goods_receipt", "Goods Receipt"
    SALES_ORDER = "sales_order", "Sales Order"
    TRANSFER = "transfer", "Transfer"
    ADJUSTMENT = "adjustment", "Adjustment"
    COUNT = "count", "Stock Count"
    RETURN = "return", "Return"
    REVERSAL = "reversal", "Reversal"
    MANUAL = "manual", "Manual"


MOVEMENT_TYPE_DIRECTION = {
    MovementType.RECEIPT: MovementDirection.IN,
    MovementType.ISSUE: MovementDirection.OUT,
    MovementType.TRANSFER_OUT: MovementDirection.OUT,
    MovementType.TRANSFER_IN: MovementDirection.IN,
    MovementType.ADJUSTMENT_IN: MovementDirection.IN,
    MovementType.ADJUSTMENT_OUT: MovementDirection.OUT,
    MovementType.COUNT_VARIANCE: MovementDirection.NEUTRAL,
    MovementType.RETURN_IN: MovementDirection.IN,
    MovementType.RETURN_OUT: MovementDirection.OUT,
    MovementType.REVERSAL: MovementDirection.NEUTRAL,
}

INBOUND_MOVEMENT_TYPES = frozenset({MovementType.RECEIPT, MovementType.TRANSFER_IN, MovementType.ADJUSTMENT_IN, MovementType.RETURN_IN})
OUTBOUND_MOVEMENT_TYPES = frozenset({MovementType.ISSUE, MovementType.TRANSFER_OUT, MovementType.ADJUSTMENT_OUT, MovementType.RETURN_OUT})
NEUTRAL_MOVEMENT_TYPES = frozenset({MovementType.COUNT_VARIANCE, MovementType.REVERSAL})

OPEN_TRANSFER_STATUSES = frozenset({TransferStatus.DRAFT, TransferStatus.PENDING, TransferStatus.APPROVED, TransferStatus.IN_TRANSIT})
OPEN_ADJUSTMENT_STATUSES = frozenset({AdjustmentStatus.DRAFT, AdjustmentStatus.PENDING_APPROVAL, AdjustmentStatus.APPROVED})
OPEN_COUNT_STATUSES = frozenset({CountStatus.OPEN, CountStatus.SUBMITTED, CountStatus.REVIEWED})
ACTIVE_RESERVATION_STATUSES = frozenset({ReservationStatus.ACTIVE})
TERMINAL_RESERVATION_STATUSES = frozenset({ReservationStatus.COMMITTED, ReservationStatus.RELEASED, ReservationStatus.EXPIRED})