# apps/sales/validators.py

import re
import uuid
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, URLValidator
from django.utils import timezone

from apps.sales.constants import (
    SALES_COUNTRY_CODE_LENGTH,
    SALES_CURRENCY_CODE_LENGTH,
    SALES_DEFAULT_MAX_MANUAL_DISCOUNT_PERCENT,
    SALES_DEFAULT_MAX_ORDER_LINES,
    SALES_DEFAULT_MAX_ORDER_QUANTITY,
    SALES_EMAIL_MAX_LENGTH,
    SALES_MAX_TAGS,
    SALES_MONEY_DECIMAL_PLACES,
    SALES_PHONE_MAX_LENGTH,
    SALES_QUANTITY_DECIMAL_PLACES,
    SALES_TAG_MAX_LENGTH,
    SALES_TAX_RATE_DECIMAL_PLACES,
    SALES_TRACKING_NUMBER_MAX_LENGTH,
    SALES_URL_MAX_LENGTH,
    SalesOrderStatus,
    ReturnStatus,
)

_ORDER_NUMBER_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-_/]{0,63}$")
_CUSTOMER_NUMBER_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-_/]{0,63}$")
_RETURN_NUMBER_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-_/]{0,63}$")
_DISPATCH_NUMBER_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-_/]{0,63}$")
_SKU_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-_.]{0,127}$")
_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
_COUNTRY_RE = re.compile(r"^[A-Z]{2}$")
_PHONE_RE = re.compile(r"^\+?[0-9][0-9\s\-().]{4,31}$")
_TRACKING_RE = re.compile(r"^[A-Za-z0-9\-_.]{1,128}$")
_TAG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-_ .]{0,63}$")
_CORRELATION_RE = re.compile(r"^[A-Za-z0-9\-_.]{1,128}$")
_IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9\-_.:]{1,128}$")

_email_validator = EmailValidator()
_url_validator = URLValidator()


def validate_order_number(value):
    if not isinstance(value, str) or not _ORDER_NUMBER_RE.match(value):
        raise ValidationError("Invalid sales order number format.")


def validate_customer_number(value):
    if not isinstance(value, str) or not _CUSTOMER_NUMBER_RE.match(value):
        raise ValidationError("Invalid customer number format.")


def validate_return_number(value):
    if not isinstance(value, str) or not _RETURN_NUMBER_RE.match(value):
        raise ValidationError("Invalid return number format.")


def validate_dispatch_number(value):
    if not isinstance(value, str) or not _DISPATCH_NUMBER_RE.match(value):
        raise ValidationError("Invalid dispatch number format.")


def validate_sku(value):
    if not isinstance(value, str) or not _SKU_RE.match(value):
        raise ValidationError("Invalid SKU format.")


def validate_currency_code(value):
    if not isinstance(value, str) or not _CURRENCY_RE.match(value):
        raise ValidationError("Currency code must be a 3-letter ISO code.")


def validate_country_code(value):
    if not isinstance(value, str) or not _COUNTRY_RE.match(value) or len(value) != SALES_COUNTRY_CODE_LENGTH:
        raise ValidationError("Country code must be a 2-letter ISO code.")


def validate_phone_number(value):
    if value in (None, ""):
        return
    if not isinstance(value, str) or len(value) > SALES_PHONE_MAX_LENGTH or not _PHONE_RE.match(value):
        raise ValidationError("Invalid phone number format.")


def validate_email_address(value):
    if not isinstance(value, str) or len(value) > SALES_EMAIL_MAX_LENGTH:
        raise ValidationError("Email address exceeds maximum length.")
    _email_validator(value)


def validate_url(value):
    if value in (None, ""):
        return
    if not isinstance(value, str) or len(value) > SALES_URL_MAX_LENGTH:
        raise ValidationError("URL exceeds maximum length.")
    _url_validator(value)


def validate_tracking_number(value):
    if value in (None, ""):
        return
    if not isinstance(value, str) or len(value) > SALES_TRACKING_NUMBER_MAX_LENGTH or not _TRACKING_RE.match(value):
        raise ValidationError("Invalid tracking number format.")


def validate_correlation_id(value):
    if value in (None, ""):
        return
    if not isinstance(value, str) or not _CORRELATION_RE.match(value):
        raise ValidationError("Invalid correlation ID format.")


def validate_idempotency_key(value):
    if value in (None, ""):
        return
    if not isinstance(value, str) or not _IDEMPOTENCY_RE.match(value):
        raise ValidationError("Invalid idempotency key format.")


def validate_tags(value):
    if value in (None, []):
        return
    if not isinstance(value, (list, tuple)):
        raise ValidationError("Tags must be a list.")
    if len(value) > SALES_MAX_TAGS:
        raise ValidationError(f"Maximum of {SALES_MAX_TAGS} tags allowed.")
    seen = set()
    for tag in value:
        if not isinstance(tag, str) or len(tag) > SALES_TAG_MAX_LENGTH or not _TAG_RE.match(tag):
            raise ValidationError("Invalid tag format.")
        normalized = tag.strip().lower()
        if normalized in seen:
            raise ValidationError("Duplicate tags are not allowed.")
        seen.add(normalized)


def validate_quantity(value, *, allow_zero=False, max_value=None):
    if value is None:
        raise ValidationError("Quantity is required.")
    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Quantity must be a valid decimal.")
    if not quantity.is_finite():
        raise ValidationError("Quantity must be finite.")
    if quantity < 0:
        raise ValidationError("Quantity cannot be negative.")
    if not allow_zero and quantity == 0:
        raise ValidationError("Quantity must be greater than zero.")
    limit = Decimal(str(max_value if max_value is not None else SALES_DEFAULT_MAX_ORDER_QUANTITY))
    if quantity > limit:
        raise ValidationError("Quantity exceeds the allowed maximum.")
    exponent = quantity.as_tuple().exponent
    if isinstance(exponent, int) and exponent < -SALES_QUANTITY_DECIMAL_PLACES:
        raise ValidationError(f"Quantity supports at most {SALES_QUANTITY_DECIMAL_PLACES} decimal places.")
    return quantity


def validate_unit_price(value, *, allow_zero=False):
    if value is None:
        raise ValidationError("Unit price is required.")
    try:
        price = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Unit price must be a valid decimal.")
    if not price.is_finite():
        raise ValidationError("Unit price must be finite.")
    if price < 0:
        raise ValidationError("Unit price cannot be negative.")
    if not allow_zero and price == 0:
        raise ValidationError("Unit price must be greater than zero.")
    exponent = price.as_tuple().exponent
    if isinstance(exponent, int) and exponent < -SALES_MONEY_DECIMAL_PLACES:
        raise ValidationError(f"Unit price supports at most {SALES_MONEY_DECIMAL_PLACES} decimal places.")
    return price


def validate_tax_rate(value, *, allow_zero=True):
    if value in (None, ""):
        if allow_zero:
            return Decimal("0")
        raise ValidationError("Tax rate is required.")
    try:
        rate = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Tax rate must be a valid decimal.")
    if not rate.is_finite():
        raise ValidationError("Tax rate must be finite.")
    if rate < 0 or rate > 100:
        raise ValidationError("Tax rate must be between 0 and 100.")
    exponent = rate.as_tuple().exponent
    if isinstance(exponent, int) and exponent < -SALES_TAX_RATE_DECIMAL_PLACES:
        raise ValidationError(f"Tax rate supports at most {SALES_TAX_RATE_DECIMAL_PLACES} decimal places.")
    return rate


def validate_discount_percent(value, *, max_percent=None):
    if value in (None, ""):
        return Decimal("0")
    try:
        percent = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Discount percentage must be a valid decimal.")
    if not percent.is_finite():
        raise ValidationError("Discount percentage must be finite.")
    limit = Decimal(str(max_percent if max_percent is not None else SALES_DEFAULT_MAX_MANUAL_DISCOUNT_PERCENT))
    if percent < 0 or percent > limit:
        raise ValidationError(f"Discount percentage must be between 0 and {limit}.")
    return percent


def validate_discount_amount(value, *, line_subtotal=None):
    if value in (None, ""):
        return Decimal("0")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Discount amount must be a valid decimal.")
    if not amount.is_finite() or amount < 0:
        raise ValidationError("Discount amount must be a non-negative finite decimal.")
    if line_subtotal is not None and amount > line_subtotal:
        raise ValidationError("Discount amount cannot exceed the line subtotal.")
    return amount


def validate_order_line_count(count, *, max_lines=None):
    if count is None or count < 1:
        raise ValidationError("Order must contain at least one line.")
    limit = int(max_lines if max_lines is not None else SALES_DEFAULT_MAX_ORDER_LINES)
    if count > limit:
        raise ValidationError(f"Order exceeds the maximum of {limit} lines.")


def validate_status_transition(current_status, new_status, allowed_map):
    if current_status == new_status:
        return
    allowed = allowed_map.get(current_status, ())
    if new_status not in allowed:
        raise ValidationError(f"Illegal status transition from '{current_status}' to '{new_status}'.")


def validate_order_cancellable(status):
    blocked = {
        SalesOrderStatus.COMPLETED,
        SalesOrderStatus.CANCELLED,
        SalesOrderStatus.RETURNED,
    }
    if status in blocked:
        raise ValidationError("Order cannot be cancelled in its current state.")


def validate_return_requestable(status):
    allowed = {
        SalesOrderStatus.DISPATCHED,
        SalesOrderStatus.COMPLETED,
        SalesOrderStatus.PARTIALLY_RETURNED,
    }
    if status not in allowed:
        raise ValidationError("Order is not eligible for a return request.")


def validate_return_transition(current_status, new_status, allowed_map):
    validate_status_transition(current_status, new_status, allowed_map)


def validate_return_window(dispatched_at, *, window_days):
    if dispatched_at is None:
        raise ValidationError("Dispatch date is required to evaluate return window.")
    if window_days is None or window_days < 0:
        raise ValidationError("Return window must be a non-negative number of days.")
    elapsed = timezone.now() - dispatched_at
    if elapsed.days > int(window_days):
        raise ValidationError("Return window has expired.")


def validate_uuid(value, *, field_name="value"):
    if value in (None, ""):
        return
    try:
        uuid.UUID(str(value))
    except (ValueError, TypeError, AttributeError):
        raise ValidationError(f"Invalid UUID for {field_name}.")


def validate_positive_int(value, *, field_name="value", allow_zero=False):
    if value is None:
        raise ValidationError(f"{field_name} is required.")
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} must be an integer.")
    if number < 0:
        raise ValidationError(f"{field_name} cannot be negative.")
    if not allow_zero and number == 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return number


def validate_currency_matches(left, right):
    if left != right:
        raise ValidationError("Currency mismatch across order records.")


def validate_datetime_not_future(value, *, field_name="date"):
    if value is None:
        return
    if value > timezone.now():
        raise ValidationError(f"{field_name} cannot be in the future.")


def validate_datetime_order(earlier, later, *, earlier_name="start", later_name="end"):
    if earlier is not None and later is not None and later < earlier:
        raise ValidationError(f"{later_name} cannot be before {earlier_name}.")


def validate_tenant_scope(record_tenant_id, expected_tenant_id):
    if record_tenant_id is None or expected_tenant_id is None:
        raise ValidationError("Tenant scope is required.")
    if record_tenant_id != expected_tenant_id:
        raise ValidationError("Record does not belong to the resolved tenant.")


def validate_config_value(key, value):
    from apps.sales.constants import SalesConfigKey

    if key == SalesConfigKey.RESERVATION_TTL_HOURS:
        return validate_positive_int(value, field_name="reservation_ttl_hours", allow_zero=True)
    if key == SalesConfigKey.APPROVAL_THRESHOLD:
        return validate_unit_price(value, allow_zero=True)
    if key == SalesConfigKey.RETURN_WINDOW_DAYS:
        return validate_positive_int(value, field_name="return_window_days", allow_zero=True)
    if key == SalesConfigKey.MAX_ORDER_LINES:
        return validate_positive_int(value, field_name="max_order_lines")
    if key == SalesConfigKey.MAX_ORDER_QUANTITY:
        return validate_quantity(value, allow_zero=True, max_value=SALES_DEFAULT_MAX_ORDER_QUANTITY)
    if key == SalesConfigKey.MAX_MANUAL_DISCOUNT_PERCENT:
        return validate_discount_percent(value, max_percent=100)
    return value