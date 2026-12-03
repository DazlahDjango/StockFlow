# apps/catalog/validators.py

import re

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.utils.translation import gettext_lazy as _

from apps.catalog.constants import (
    CATALOG_ATTRIBUTE_CODE_MAX_LENGTH,
    CATALOG_ATTRIBUTE_CODE_PATTERN,
    CATALOG_BARCODE_MAX_LENGTH,
    CATALOG_BARCODE_PATTERN,
    CATALOG_COLOR_MAX_LENGTH,
    CATALOG_COLOR_PATTERN,
    CATALOG_CURRENCY_MAX_LENGTH,
    CATALOG_CURRENCY_PATTERN,
    CATALOG_IMAGE_ALT_MAX_LENGTH,
    CATALOG_IMAGE_URL_MAX_LENGTH,
    CATALOG_NAME_MAX_LENGTH,
    CATALOG_SKU_MAX_LENGTH,
    CATALOG_SKU_PATTERN,
    CATALOG_SLUG_MAX_LENGTH,
    CATALOG_SLUG_PATTERN,
    CATALOG_UOM_CODE_MAX_LENGTH,
    CATALOG_UOM_CODE_PATTERN,
    CATALOG_UOM_SYMBOL_MAX_LENGTH,
)

_SKU_RE = re.compile(CATALOG_SKU_PATTERN)
_SLUG_RE = re.compile(CATALOG_SLUG_PATTERN)
_UOM_CODE_RE = re.compile(CATALOG_UOM_CODE_PATTERN)
_ATTRIBUTE_CODE_RE = re.compile(CATALOG_ATTRIBUTE_CODE_PATTERN)
_BARCODE_RE = re.compile(CATALOG_BARCODE_PATTERN)
_COLOR_RE = re.compile(CATALOG_COLOR_PATTERN)
_CURRENCY_RE = re.compile(CATALOG_CURRENCY_PATTERN)


def validate_catalog_name(value):
    if value is None:
        raise ValidationError(_("Name is required."))
    value = value.strip()
    if not value:
        raise ValidationError(_("Name cannot be blank."))
    if len(value) > CATALOG_NAME_MAX_LENGTH:
        raise ValidationError(_("Name must be at most %(max)d characters.") % {"max": CATALOG_NAME_MAX_LENGTH})
    return value


def validate_catalog_slug(value):
    if value is None:
        raise ValidationError(_("Slug is required."))
    value = value.strip().lower()
    if not value:
        raise ValidationError(_("Slug cannot be blank."))
    if len(value) > CATALOG_SLUG_MAX_LENGTH:
        raise ValidationError(_("Slug must be at most %(max)d characters.") % {"max": CATALOG_SLUG_MAX_LENGTH})
    if not _SLUG_RE.match(value):
        raise ValidationError(_("Slug must be lowercase alphanumeric with single hyphens."))
    return value


def validate_catalog_sku(value):
    if value is None:
        raise ValidationError(_("SKU is required."))
    value = value.strip()
    if not value:
        raise ValidationError(_("SKU cannot be blank."))
    if len(value) > CATALOG_SKU_MAX_LENGTH:
        raise ValidationError(_("SKU must be at most %(max)d characters.") % {"max": CATALOG_SKU_MAX_LENGTH})
    if not _SKU_RE.match(value):
        raise ValidationError(_("SKU contains invalid characters."))
    return value


def validate_catalog_barcode(value):
    if value in (None, ""):
        return value
    value = value.strip()
    if len(value) > CATALOG_BARCODE_MAX_LENGTH:
        raise ValidationError(_("Barcode must be at most %(max)d characters.") % {"max": CATALOG_BARCODE_MAX_LENGTH})
    if not _BARCODE_RE.match(value):
        raise ValidationError(_("Barcode contains invalid characters."))
    return value


def validate_uom_code(value):
    if value is None:
        raise ValidationError(_("Unit of measure code is required."))
    value = value.strip()
    if not value:
        raise ValidationError(_("Unit of measure code cannot be blank."))
    if len(value) > CATALOG_UOM_CODE_MAX_LENGTH:
        raise ValidationError(_("Unit of measure code must be at most %(max)d characters.") % {"max": CATALOG_UOM_CODE_MAX_LENGTH})
    if not _UOM_CODE_RE.match(value):
        raise ValidationError(_("Unit of measure code contains invalid characters."))
    return value


def validate_uom_symbol(value):
    if value in (None, ""):
        return value
    value = value.strip()
    if len(value) > CATALOG_UOM_SYMBOL_MAX_LENGTH:
        raise ValidationError(_("Unit of measure symbol must be at most %(max)d characters.") % {"max": CATALOG_UOM_SYMBOL_MAX_LENGTH})
    return value


def validate_attribute_code(value):
    if value is None:
        raise ValidationError(_("Attribute code is required."))
    value = value.strip().lower()
    if not value:
        raise ValidationError(_("Attribute code cannot be blank."))
    if len(value) > CATALOG_ATTRIBUTE_CODE_MAX_LENGTH:
        raise ValidationError(_("Attribute code must be at most %(max)d characters.") % {"max": CATALOG_ATTRIBUTE_CODE_MAX_LENGTH})
    if not _ATTRIBUTE_CODE_RE.match(value):
        raise ValidationError(_("Attribute code must be lowercase alphanumeric with separators."))
    return value


def validate_color_hex(value):
    if value in (None, ""):
        return value
    value = value.strip()
    if len(value) > CATALOG_COLOR_MAX_LENGTH:
        raise ValidationError(_("Color must be at most %(max)d characters.") % {"max": CATALOG_COLOR_MAX_LENGTH})
    if not _COLOR_RE.match(value):
        raise ValidationError(_("Color must be a valid hex code."))
    return value


def validate_currency_code(value):
    if value in (None, ""):
        return value
    value = value.strip().upper()
    if len(value) > CATALOG_CURRENCY_MAX_LENGTH:
        raise ValidationError(_("Currency must be at most %(max)d characters.") % {"max": CATALOG_CURRENCY_MAX_LENGTH})
    if not _CURRENCY_RE.match(value):
        raise ValidationError(_("Currency must be a three-letter ISO code."))
    return value


def validate_image_url(value):
    if value in (None, ""):
        return value
    value = value.strip()
    if len(value) > CATALOG_IMAGE_URL_MAX_LENGTH:
        raise ValidationError(_("Image URL must be at most %(max)d characters.") % {"max": CATALOG_IMAGE_URL_MAX_LENGTH})
    URLValidator()(value)
    return value


def validate_image_alt(value):
    if value in (None, ""):
        return value
    value = value.strip()
    if len(value) > CATALOG_IMAGE_ALT_MAX_LENGTH:
        raise ValidationError(_("Image alt text must be at most %(max)d characters.") % {"max": CATALOG_IMAGE_ALT_MAX_LENGTH})
    return value


def validate_positive_quantity(value):
    if value is None:
        raise ValidationError(_("Quantity is required."))
    if value < 0:
        raise ValidationError(_("Quantity cannot be negative."))
    return value


def validate_non_negative_decimal(value):
    if value is None:
        raise ValidationError(_("Value is required."))
    if value < 0:
        raise ValidationError(_("Value cannot be negative."))
    return value


def validate_category_parent_not_self(instance, parent):
    if parent is None:
        return
    if instance.pk and parent.pk == instance.pk:
        raise ValidationError(_("A category cannot be its own parent."))


def validate_no_cycles(instance, parent):
    if parent is None:
        return
    seen = set()
    current = parent
    while current is not None:
        if instance.pk and current.pk == instance.pk:
            raise ValidationError(_("Category hierarchy would create a cycle."))
        if current.pk in seen:
            break
        seen.add(current.pk)
        current = current.parent