import re
from uuid import UUID

from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.inventory.constants import IDEMPOTENCY_KEY_MAX_LENGTH, IDEMPOTENCY_KEY_MIN_LENGTH, MOVEMENT_NOTE_MAX_LENGTH, MOVEMENT_REFERENCE_MAX_LENGTH, MOVEMENT_TYPE_DIRECTION, QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS, REASON_CODE_MAX_LENGTH, MovementDirection, MovementType

_MOVEMENT_REFERENCE_PATTERN = re.compile(r"^[A-Za-z0-9._:-]+$")
_REASON_CODE_PATTERN = re.compile(r"^[A-Z0-9_]+$")
_IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9._:-]+$")
_CONTROL_CHAR_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def validate_positive_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.")
    if value <= 0:
        raise ValidationError("Quantity must be greater than zero.")
    validate_quantity_precision(value)


def validate_non_negative_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.")
    if value < 0:
        raise ValidationError("Quantity must not be negative.")
    validate_quantity_precision(value)


def validate_nonzero_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.")
    if value == 0:
        raise ValidationError("Quantity must not be zero.")
    validate_quantity_precision(value)


def validate_quantity_precision(value):
    if value is None:
        raise ValidationError("Quantity is required.")
    exponent = value.as_tuple().exponent
    if exponent < -QUANTITY_DECIMAL_PLACES:
        raise ValidationError(f"Quantity must not exceed {QUANTITY_DECIMAL_PLACES} decimal places.")
    digits = len(value.as_tuple().digits)
    if digits > QUANTITY_MAX_DIGITS:
        raise ValidationError(f"Quantity must not exceed {QUANTITY_MAX_DIGITS} digits.")


def validate_movement_reference(value):
    if value is None:
        raise ValidationError("Movement reference is required.")
    if not isinstance(value, str):
        raise ValidationError("Movement reference must be a string.")
    if not value.strip():
        raise ValidationError("Movement reference must not be blank.")
    if len(value) > MOVEMENT_REFERENCE_MAX_LENGTH:
        raise ValidationError(f"Movement reference must not exceed {MOVEMENT_REFERENCE_MAX_LENGTH} characters.")
    if not _MOVEMENT_REFERENCE_PATTERN.match(value):
        raise ValidationError("Movement reference may only contain letters, digits, dot, underscore, colon or hyphen.")


def validate_idempotency_key(value):
    if value is None:
        raise ValidationError("Idempotency key is required.")
    if not isinstance(value, str):
        raise ValidationError("Idempotency key must be a string.")
    if len(value) < IDEMPOTENCY_KEY_MIN_LENGTH:
        raise ValidationError(f"Idempotency key must be at least {IDEMPOTENCY_KEY_MIN_LENGTH} characters.")
    if len(value) > IDEMPOTENCY_KEY_MAX_LENGTH:
        raise ValidationError(f"Idempotency key must not exceed {IDEMPOTENCY_KEY_MAX_LENGTH} characters.")
    if not _IDEMPOTENCY_KEY_PATTERN.match(value):
        raise ValidationError("Idempotency key may only contain letters, digits, dot, underscore, colon or hyphen.")


def validate_movement_note(value):
    if value is None or value == "":
        return
    if not isinstance(value, str):
        raise ValidationError("Movement note must be a string.")
    if len(value) > MOVEMENT_NOTE_MAX_LENGTH:
        raise ValidationError(f"Movement note must not exceed {MOVEMENT_NOTE_MAX_LENGTH} characters.")
    if _CONTROL_CHAR_PATTERN.search(value):
        raise ValidationError("Movement note must not contain control characters.")


def validate_reason_code(value):
    if value is None:
        raise ValidationError("Reason code is required.")
    if not isinstance(value, str):
        raise ValidationError("Reason code must be a string.")
    if not value:
        raise ValidationError("Reason code must not be blank.")
    if len(value) > REASON_CODE_MAX_LENGTH:
        raise ValidationError(f"Reason code must not exceed {REASON_CODE_MAX_LENGTH} characters.")
    if not _REASON_CODE_PATTERN.match(value):
        raise ValidationError("Reason code may only contain uppercase letters, digits and underscore.")


def validate_movement_type_direction(movement_type, direction):
    if movement_type is None:
        raise ValidationError("Movement type is required.")
    if direction is None:
        raise ValidationError("Movement direction is required.")
    expected = MOVEMENT_TYPE_DIRECTION.get(movement_type)
    if expected is None:
        raise ValidationError(f"Unknown movement type: {movement_type}.")
    if direction != expected:
        raise ValidationError(f"Movement type {movement_type} requires direction {expected}, received {direction}.")


def validate_movement_type(value):
    if value is None:
        raise ValidationError("Movement type is required.")
    if value not in MovementType.values:
        raise ValidationError(f"Unknown movement type: {value}.")


def validate_movement_direction(value):
    if value is None:
        raise ValidationError("Movement direction is required.")
    if value not in MovementDirection.values:
        raise ValidationError(f"Unknown movement direction: {value}.")


def validate_date_range(start, end):
    if start is not None and end is not None and start > end:
        raise ValidationError("Start date must not be after end date.")


def validate_not_future(value):
    if value is not None and value > timezone.now():
        raise ValidationError("Date must not be in the future.")


def validate_tenant_match(tenant_id, object_tenant_id):
    if tenant_id is None or object_tenant_id is None:
        raise ValidationError("Tenant identity is required.")
    if tenant_id != object_tenant_id:
        raise ValidationError("Object does not belong to the provided tenant.")


def validate_uuid(value):
    if value is None:
        raise ValidationError("Identifier is required.")
    if isinstance(value, UUID):
        return
    try:
        UUID(str(value))
    except (ValueError, TypeError, AttributeError):
        raise ValidationError("Identifier must be a valid UUID.")


def validate_reference_type_pair(reference_type, reference_id):
    if reference_type is None and reference_id:
        raise ValidationError("Reference id provided without reference type.")
    if reference_type is not None and not reference_id:
        raise ValidationError("Reference type provided without reference id.")