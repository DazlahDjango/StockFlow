import re
import unicodedata

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

from apps.warehouse.constants import (
    LOCATION_CODE_MAX_LENGTH,
    LOCATION_NAME_MAX_LENGTH,
    LOCATION_SLUG_MAX_LENGTH,
    RESERVED_LOCATION_CODES,
    RESERVED_WAREHOUSE_SLUGS,
    SETTINGS_ALLOWED_CUSTOM_KEYS_MAX,
    SETTINGS_CUSTOM_KEY_MAX_LENGTH,
    SETTINGS_CUSTOM_VALUE_MAX_LENGTH,
    WAREHOUSE_CODE_MAX_LENGTH,
    WAREHOUSE_NAME_MAX_LENGTH,
    WAREHOUSE_SLUG_MAX_LENGTH,
)


WAREHOUSE_CODE_PATTERN = r"^[A-Z0-9][A-Z0-9_\-]*$"
WAREHOUSE_SLUG_PATTERN = r"^[a-z0-9][a-z0-9\-]*$"
LOCATION_CODE_PATTERN = r"^[A-Z0-9][A-Z0-9_\-\.]*$"
LOCATION_SLUG_PATTERN = r"^[a-z0-9][a-z0-9\-\.]*$"
SETTINGS_KEY_PATTERN = r"^[a-z][a-z0-9_]*$"
PHONE_PATTERN = r"^\+?[0-9 ()\-]{6,32}$"

warehouse_code_validator = RegexValidator(regex=WAREHOUSE_CODE_PATTERN, message=_("Warehouse code must start with an alphanumeric character and contain only uppercase letters, digits, underscores or hyphens."), code="invalid_warehouse_code")
warehouse_slug_validator = RegexValidator(regex=WAREHOUSE_SLUG_PATTERN, message=_("Warehouse slug must start with a lowercase alphanumeric character and contain only lowercase letters, digits or hyphens."), code="invalid_warehouse_slug")
location_code_validator = RegexValidator(regex=LOCATION_CODE_PATTERN, message=_("Location code must start with an alphanumeric character and contain only uppercase letters, digits, underscores, hyphens or dots."), code="invalid_location_code")
location_slug_validator = RegexValidator(regex=LOCATION_SLUG_PATTERN, message=_("Location slug must start with a lowercase alphanumeric character and contain only lowercase letters, digits, hyphens or dots."), code="invalid_location_slug")
settings_key_validator = RegexValidator(regex=SETTINGS_KEY_PATTERN, message=_("Setting key must be snake_case starting with a lowercase letter."), code="invalid_settings_key")
phone_validator = RegexValidator(regex=PHONE_PATTERN, message=_("Enter a valid phone number."), code="invalid_phone")


def validate_warehouse_code(value):
    if not value or not value.strip():
        raise ValidationError(_("Warehouse code is required."), code="warehouse_code_required")
    value = value.strip().upper()
    if len(value) > WAREHOUSE_CODE_MAX_LENGTH:
        raise ValidationError(_("Warehouse code must be at most %(max)s characters.") % {"max": WAREHOUSE_CODE_MAX_LENGTH}, code="warehouse_code_too_long")
    warehouse_code_validator(value)


def validate_warehouse_slug(value):
    if not value or not value.strip():
        raise ValidationError(_("Warehouse slug is required."), code="warehouse_slug_required")
    value = value.strip().lower()
    if len(value) > WAREHOUSE_SLUG_MAX_LENGTH:
        raise ValidationError(_("Warehouse slug must be at most %(max)s characters.") % {"max": WAREHOUSE_SLUG_MAX_LENGTH}, code="warehouse_slug_too_long")
    if value in RESERVED_WAREHOUSE_SLUGS:
        raise ValidationError(_("Warehouse slug '%(slug)s' is reserved.") % {"slug": value}, code="warehouse_slug_reserved")
    warehouse_slug_validator(value)


def validate_warehouse_name(value):
    if not value or not value.strip():
        raise ValidationError(_("Warehouse name is required."), code="warehouse_name_required")
    if len(value.strip()) > WAREHOUSE_NAME_MAX_LENGTH:
        raise ValidationError(_("Warehouse name must be at most %(max)s characters.") % {"max": WAREHOUSE_NAME_MAX_LENGTH}, code="warehouse_name_too_long")


def validate_location_code(value):
    if not value or not value.strip():
        raise ValidationError(_("Location code is required."), code="location_code_required")
    value = value.strip().upper()
    if len(value) > LOCATION_CODE_MAX_LENGTH:
        raise ValidationError(_("Location code must be at most %(max)s characters.") % {"max": LOCATION_CODE_MAX_LENGTH}, code="location_code_too_long")
    if value in RESERVED_LOCATION_CODES:
        raise ValidationError(_("Location code '%(code)s' is reserved.") % {"code": value}, code="location_code_reserved")
    location_code_validator(value)


def validate_location_slug(value):
    if not value or not value.strip():
        raise ValidationError(_("Location slug is required."), code="location_slug_required")
    value = value.strip().lower()
    if len(value) > LOCATION_SLUG_MAX_LENGTH:
        raise ValidationError(_("Location slug must be at most %(max)s characters.") % {"max": LOCATION_SLUG_MAX_LENGTH}, code="location_slug_too_long")
    location_slug_validator(value)


def validate_location_name(value):
    if not value or not value.strip():
        raise ValidationError(_("Location name is required."), code="location_name_required")
    if len(value.strip()) > LOCATION_NAME_MAX_LENGTH:
        raise ValidationError(_("Location name must be at most %(max)s characters.") % {"max": LOCATION_NAME_MAX_LENGTH}, code="location_name_too_long")


def normalize_slug(value):
    if value is None:
        return ""
    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w\s\-]", "", value).strip().lower()
    value = re.sub(r"[\s_]+", "-", value)
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def normalize_code(value):
    if value is None:
        return ""
    value = str(value).strip().upper()
    value = re.sub(r"[^A-Z0-9_\-]", "_", value)
    value = re.sub(r"_{2,}", "_", value)
    return value.strip("_-")


def validate_settings_custom_keys(value):
    if value is None:
        return
    if not isinstance(value, dict):
        raise ValidationError(_("Custom settings must be a dictionary."), code="settings_custom_not_dict")
    if len(value) > SETTINGS_ALLOWED_CUSTOM_KEYS_MAX:
        raise ValidationError(_("At most %(max)s custom settings are allowed.") % {"max": SETTINGS_ALLOWED_CUSTOM_KEYS_MAX}, code="settings_custom_too_many")
    for key, val in value.items():
        if not isinstance(key, str) or len(key) > SETTINGS_CUSTOM_KEY_MAX_LENGTH:
            raise ValidationError(_("Custom setting key '%(key)s' is invalid or too long.") % {"key": key}, code="settings_custom_key_invalid")
        settings_key_validator(key)
        if isinstance(val, str) and len(val) > SETTINGS_CUSTOM_VALUE_MAX_LENGTH:
            raise ValidationError(_("Custom setting '%(key)s' value is too long.") % {"key": key}, code="settings_custom_value_too_long")


def validate_capacity_value(value):
    if value is None:
        return
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        raise ValidationError(_("Capacity value must be numeric."), code="capacity_not_numeric")
    if numeric < 0:
        raise ValidationError(_("Capacity value cannot be negative."), code="capacity_negative")


def validate_location_parent_chain(child, parent):
    if parent is None:
        return
    if child is not None and child.pk is not None and parent.pk == child.pk:
        raise ValidationError(_("A location cannot be its own parent."), code="location_self_parent")
    if child is not None and child.pk is not None:
        ancestor = parent
        while ancestor is not None:
            if ancestor.pk == child.pk:
                raise ValidationError(_("Cannot move a location under one of its descendants."), code="location_cyclic_parent")
            ancestor = getattr(ancestor, "parent", None)