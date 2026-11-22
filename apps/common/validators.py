from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator


safe_slug_validator = RegexValidator(
    regex=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    message="Enter a valid slug consisting of lowercase letters, digits and hyphens.",
    code="invalid_slug",
)


def validate_non_negative_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.", code="quantity_required")
    if value < 0:
        raise ValidationError("Quantity cannot be negative.", code="quantity_negative")


def validate_positive_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.", code="quantity_required")
    if value <= 0:
        raise ValidationError("Quantity must be greater than zero.", code="quantity_not_positive")


def validate_decimal_precision(value, *, places: int, max_digits: int):
    try:
        dec = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValidationError("Enter a valid decimal value.", code="invalid_decimal")
    if abs(dec.as_tuple().exponent) > places:
        raise ValidationError(f"At most {places} decimal places are allowed.", code="decimal_places")
    if len(dec.as_tuple().digits) > max_digits:
        raise ValidationError(f"At most {max_digits} digits are allowed.", code="decimal_digits")