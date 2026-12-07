import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone

from apps.procurement.constants import (
    APPROVAL_NOTE_MAX_LENGTH,
    APPROVAL_STEP_ORDER_MIN,
    CANCELLATION_REASON_MAX_LENGTH,
    CURRENCY_CODE_LENGTH,
    CURRENCY_CODE_MAX_LENGTH,
    EXTERNAL_REFERENCE_MAX_LENGTH,
    LINE_NOTE_MAX_LENGTH,
    ORDER_LINE_DISCOUNT_PERCENT_MAX,
    ORDER_LINE_DISCOUNT_PERCENT_MIN,
    ORDER_LINE_QUANTITY_MIN,
    ORDER_LINE_TAX_PERCENT_MAX,
    ORDER_LINE_TAX_PERCENT_MIN,
    ORDER_LINE_UNIT_PRICE_MIN,
    ORDER_NOTE_MAX_LENGTH,
    OVER_RECEIPT_TOLERANCE_PERCENT_MAX,
    PRODUCT_SKU_MAX_LENGTH,
    PURCHASE_ORDER_NUMBER_MAX_LENGTH,
    PURCHASE_REQUEST_NUMBER_MAX_LENGTH,
    GOODS_RECEIPT_NUMBER_MAX_LENGTH,
    RECEIPT_LINE_QUANTITY_MIN,
    RECEIPT_NOTE_MAX_LENGTH,
    REFERENCE_MAX_LENGTH,
    REJECTION_REASON_MAX_LENGTH,
    REVERSAL_REASON_MAX_LENGTH,
    SEQUENCE_PADDING_MAX,
    SEQUENCE_PADDING_MIN,
    SEQUENCE_PREFIX_MAX_LENGTH,
    SEQUENCE_STEP_MIN,
    SUPPLIER_ADDRESS_MAX_LENGTH,
    SUPPLIER_CONTACT_MAX_LENGTH,
    SUPPLIER_EMAIL_MAX_LENGTH,
    SUPPLIER_PHONE_MAX_LENGTH,
    SUPPLIER_REFERENCE_MAX_LENGTH,
    TRACKING_NUMBER_MAX_LENGTH,
    UNIT_OF_MEASURE_MAX_LENGTH,
    WAREHOUSE_REFERENCE_MAX_LENGTH,
)


ALPHANUMERIC_DASH_UNDERSCORE = RegexValidator(regex=r"^[A-Za-z0-9_\-]+$", message="Only letters, numbers, hyphens and underscores are allowed.")
ALPHANUMERIC_DASH_UNDERSCORE_SLASH = RegexValidator(regex=r"^[A-Za-z0-9_\-/]+$", message="Only letters, numbers, hyphens, underscores and slashes are allowed.")
ALPHANUMERIC_SPACE_DASH_UNDERSCORE_DOT = RegexValidator(regex=r"^[A-Za-z0-9 _\-.]+$", message="Only letters, numbers, spaces, hyphens, underscores and dots are allowed.")
CURRENCY_CODE_VALIDATOR = RegexValidator(regex=r"^[A-Z]{3}$", message="Currency code must be three uppercase letters.")
EMAIL_VALIDATOR = RegexValidator(regex=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Enter a valid email address.")
PHONE_VALIDATOR = RegexValidator(regex=r"^\+?[0-9\s\-()]{6,32}$", message="Enter a valid phone number.")
SKU_VALIDATOR = RegexValidator(regex=r"^[A-Za-z0-9_\-]+$", message="SKU may only contain letters, numbers, hyphens and underscores.")
SEQUENCE_PREFIX_VALIDATOR = RegexValidator(regex=r"^[A-Z0-9\-_]+$", message="Sequence prefix may only contain uppercase letters, numbers, hyphens and underscores.")
NUMBER_VALIDATOR = RegexValidator(regex=r"^[A-Za-z0-9_\-/]+$", message="Number may only contain letters, numbers, hyphens, underscores and slashes.")


def validate_purchase_request_number(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Purchase request number cannot be empty.")
    if len(value) > PURCHASE_REQUEST_NUMBER_MAX_LENGTH:
        raise ValidationError(f"Purchase request number cannot exceed {PURCHASE_REQUEST_NUMBER_MAX_LENGTH} characters.")
    NUMBER_VALIDATOR(value)


def validate_purchase_order_number(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Purchase order number cannot be empty.")
    if len(value) > PURCHASE_ORDER_NUMBER_MAX_LENGTH:
        raise ValidationError(f"Purchase order number cannot exceed {PURCHASE_ORDER_NUMBER_MAX_LENGTH} characters.")
    NUMBER_VALIDATOR(value)


def validate_goods_receipt_number(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Goods receipt number cannot be empty.")
    if len(value) > GOODS_RECEIPT_NUMBER_MAX_LENGTH:
        raise ValidationError(f"Goods receipt number cannot exceed {GOODS_RECEIPT_NUMBER_MAX_LENGTH} characters.")
    NUMBER_VALIDATOR(value)


def validate_sequence_prefix(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Sequence prefix cannot be empty.")
    if len(value) > SEQUENCE_PREFIX_MAX_LENGTH:
        raise ValidationError(f"Sequence prefix cannot exceed {SEQUENCE_PREFIX_MAX_LENGTH} characters.")
    SEQUENCE_PREFIX_VALIDATOR(value)


def validate_sequence_padding(value):
    if value is None:
        return
    if not isinstance(value, int):
        raise ValidationError("Sequence padding must be an integer.")
    if value < SEQUENCE_PADDING_MIN or value > SEQUENCE_PADDING_MAX:
        raise ValidationError(f"Sequence padding must be between {SEQUENCE_PADDING_MIN} and {SEQUENCE_PADDING_MAX}.")


def validate_sequence_step(value):
    if value is None:
        return
    if not isinstance(value, int):
        raise ValidationError("Sequence step must be an integer.")
    if value < SEQUENCE_STEP_MIN:
        raise ValidationError(f"Sequence step must be at least {SEQUENCE_STEP_MIN}.")


def validate_currency_code(value):
    if value is None:
        return
    value = str(value).strip().upper()
    if len(value) < CURRENCY_CODE_LENGTH or len(value) > CURRENCY_CODE_MAX_LENGTH:
        raise ValidationError(f"Currency code must be between {CURRENCY_CODE_LENGTH} and {CURRENCY_CODE_MAX_LENGTH} characters.")
    CURRENCY_CODE_VALIDATOR(value)


def validate_over_receipt_tolerance_percent(value):
    if value is None:
        return
    if value < 0 or value > OVER_RECEIPT_TOLERANCE_PERCENT_MAX:
        raise ValidationError(f"Over receipt tolerance percent must be between 0 and {OVER_RECEIPT_TOLERANCE_PERCENT_MAX}.")


def validate_approval_step_order(value):
    if value is None:
        return
    if value < APPROVAL_STEP_ORDER_MIN:
        raise ValidationError(f"Approval step order must be at least {APPROVAL_STEP_ORDER_MIN}.")


def validate_approval_note(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > APPROVAL_NOTE_MAX_LENGTH:
        raise ValidationError(f"Approval note cannot exceed {APPROVAL_NOTE_MAX_LENGTH} characters.")


def validate_order_note(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > ORDER_NOTE_MAX_LENGTH:
        raise ValidationError(f"Order note cannot exceed {ORDER_NOTE_MAX_LENGTH} characters.")


def validate_receipt_note(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > RECEIPT_NOTE_MAX_LENGTH:
        raise ValidationError(f"Receipt note cannot exceed {RECEIPT_NOTE_MAX_LENGTH} characters.")


def validate_cancellation_reason(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Cancellation reason is required.")
    if len(value) > CANCELLATION_REASON_MAX_LENGTH:
        raise ValidationError(f"Cancellation reason cannot exceed {CANCELLATION_REASON_MAX_LENGTH} characters.")


def validate_rejection_reason(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Rejection reason is required.")
    if len(value) > REJECTION_REASON_MAX_LENGTH:
        raise ValidationError(f"Rejection reason cannot exceed {REJECTION_REASON_MAX_LENGTH} characters.")


def validate_reversal_reason(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Reversal reason is required.")
    if len(value) > REVERSAL_REASON_MAX_LENGTH:
        raise ValidationError(f"Reversal reason cannot exceed {REVERSAL_REASON_MAX_LENGTH} characters.")


def validate_line_note(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > LINE_NOTE_MAX_LENGTH:
        raise ValidationError(f"Line note cannot exceed {LINE_NOTE_MAX_LENGTH} characters.")


def validate_reference(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > REFERENCE_MAX_LENGTH:
        raise ValidationError(f"Reference cannot exceed {REFERENCE_MAX_LENGTH} characters.")


def validate_external_reference(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > EXTERNAL_REFERENCE_MAX_LENGTH:
        raise ValidationError(f"External reference cannot exceed {EXTERNAL_REFERENCE_MAX_LENGTH} characters.")


def validate_tracking_number(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > TRACKING_NUMBER_MAX_LENGTH:
        raise ValidationError(f"Tracking number cannot exceed {TRACKING_NUMBER_MAX_LENGTH} characters.")


def validate_supplier_reference(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > SUPPLIER_REFERENCE_MAX_LENGTH:
        raise ValidationError(f"Supplier reference cannot exceed {SUPPLIER_REFERENCE_MAX_LENGTH} characters.")


def validate_supplier_contact_name(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > SUPPLIER_CONTACT_MAX_LENGTH:
        raise ValidationError(f"Supplier contact name cannot exceed {SUPPLIER_CONTACT_MAX_LENGTH} characters.")


def validate_supplier_email(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        return
    if len(value) > SUPPLIER_EMAIL_MAX_LENGTH:
        raise ValidationError(f"Supplier email cannot exceed {SUPPLIER_EMAIL_MAX_LENGTH} characters.")
    EMAIL_VALIDATOR(value)


def validate_supplier_phone(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        return
    if len(value) > SUPPLIER_PHONE_MAX_LENGTH:
        raise ValidationError(f"Supplier phone cannot exceed {SUPPLIER_PHONE_MAX_LENGTH} characters.")
    PHONE_VALIDATOR(value)


def validate_supplier_address(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > SUPPLIER_ADDRESS_MAX_LENGTH:
        raise ValidationError(f"Supplier address cannot exceed {SUPPLIER_ADDRESS_MAX_LENGTH} characters.")


def validate_warehouse_reference(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > WAREHOUSE_REFERENCE_MAX_LENGTH:
        raise ValidationError(f"Warehouse reference cannot exceed {WAREHOUSE_REFERENCE_MAX_LENGTH} characters.")


def validate_product_sku(value):
    if value is None:
        return
    value = str(value).strip()
    if not value:
        raise ValidationError("Product SKU cannot be empty.")
    if len(value) > PRODUCT_SKU_MAX_LENGTH:
        raise ValidationError(f"Product SKU cannot exceed {PRODUCT_SKU_MAX_LENGTH} characters.")
    SKU_VALIDATOR(value)


def validate_unit_of_measure(value):
    if value is None:
        return
    value = str(value).strip()
    if len(value) > UNIT_OF_MEASURE_MAX_LENGTH:
        raise ValidationError(f"Unit of measure cannot exceed {UNIT_OF_MEASURE_MAX_LENGTH} characters.")


def validate_order_line_quantity(value):
    if value is None:
        raise ValidationError("Order line quantity is required.")
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Order line quantity must be a decimal number.")
    if value <= Decimal(ORDER_LINE_QUANTITY_MIN):
        raise ValidationError(f"Order line quantity must be greater than {ORDER_LINE_QUANTITY_MIN}.")


def validate_order_line_unit_price(value):
    if value is None:
        raise ValidationError("Order line unit price is required.")
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Order line unit price must be a decimal number.")
    if value < Decimal(ORDER_LINE_UNIT_PRICE_MIN):
        raise ValidationError(f"Order line unit price cannot be less than {ORDER_LINE_UNIT_PRICE_MIN}.")


def validate_order_line_discount_percent(value):
    if value is None:
        return
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Discount percent must be a decimal number.")
    if value < Decimal(ORDER_LINE_DISCOUNT_PERCENT_MIN) or value > Decimal(ORDER_LINE_DISCOUNT_PERCENT_MAX):
        raise ValidationError(f"Discount percent must be between {ORDER_LINE_DISCOUNT_PERCENT_MIN} and {ORDER_LINE_DISCOUNT_PERCENT_MAX}.")


def validate_order_line_tax_percent(value):
    if value is None:
        return
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Tax percent must be a decimal number.")
    if value < Decimal(ORDER_LINE_TAX_PERCENT_MIN) or value > Decimal(ORDER_LINE_TAX_PERCENT_MAX):
        raise ValidationError(f"Tax percent must be between {ORDER_LINE_TAX_PERCENT_MIN} and {ORDER_LINE_TAX_PERCENT_MAX}.")


def validate_receipt_line_quantity(value):
    if value is None:
        raise ValidationError("Receipt line quantity is required.")
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Receipt line quantity must be a decimal number.")
    if value <= Decimal(RECEIPT_LINE_QUANTITY_MIN):
        raise ValidationError(f"Receipt line quantity must be greater than {RECEIPT_LINE_QUANTITY_MIN}.")


def validate_positive_decimal(value):
    if value is None:
        return
    try:
        value = Decimal(value)
    except Exception:
        raise ValidationError("Value must be a decimal number.")
    if value < 0:
        raise ValidationError("Value cannot be negative.")


def validate_future_or_present_date(value):
    if value is None:
        return
    if value < timezone.now().date():
        raise ValidationError("Date cannot be in the past.")


def validate_present_or_past_date(value):
    if value is None:
        return
    if value > timezone.now().date():
        raise ValidationError("Date cannot be in the future.")


def validate_currency_matches_tenant(value, tenant):
    if value is None or tenant is None:
        return
    tenant_currency = getattr(tenant, "currency", None)
    if tenant_currency and str(value).upper() != str(tenant_currency).upper():
        raise ValidationError(f"Currency must match tenant currency {tenant_currency}.")


def validate_same_tenant(obj_a, obj_b):
    if obj_a is None or obj_b is None:
        return
    tenant_a = getattr(obj_a, "tenant_id", None)
    tenant_b = getattr(obj_b, "tenant_id", None)
    if tenant_a is None or tenant_b is None:
        raise ValidationError("Tenant context is required for this validation.")
    if tenant_a != tenant_b:
        raise ValidationError("Cross-tenant reference is not allowed.")