import re

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

from apps.tenants.constants import (
    TENANT_COUNTRY_CODE_LENGTH,
    TENANT_CURRENCY_CODE_LENGTH,
    TENANT_SLUG_MAX_LENGTH,
)


RESERVED_TENANT_SLUGS = frozenset({
    "admin", "api", "app", "auth", "billing", "blog", "dashboard", "docs",
    "help", "login", "logout", "mail", "metrics", "root", "signup", "static",
    "status", "support", "system", "t", "tenant", "tenants", "user", "users",
    "www",
})

_COUNTRY_CODE_RE = re.compile(r"^[A-Z]{2}$")
_CURRENCY_CODE_RE = re.compile(r"^[A-Z]{3}$")
_TIMEZONE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_+\-/]*$")
_HOSTNAME_RE = re.compile(r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*$")


tenant_slug_validator = RegexValidator(
    regex=r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$",
    message="Enter a valid slug: lowercase letters, digits and hyphens; must start and end with a letter or digit.",
    code="invalid_tenant_slug",
)


def validate_tenant_slug(value):
    if not value:
        raise ValidationError("Slug is required.", code="slug_required")
    if len(value) > TENANT_SLUG_MAX_LENGTH:
        raise ValidationError("Slug is too long.", code="slug_too_long")
    tenant_slug_validator(value)
    if value in RESERVED_TENANT_SLUGS:
        raise ValidationError("This slug is reserved.", code="slug_reserved")


def validate_country_code(value):
    if not value:
        return value
    if len(value) != TENANT_COUNTRY_CODE_LENGTH:
        raise ValidationError("Country code must be 2 characters.", code="country_length")
    if not _COUNTRY_CODE_RE.match(value):
        raise ValidationError("Country code must be two uppercase letters.", code="country_format")


def validate_currency_code(value):
    if not value:
        return value
    if len(value) != TENANT_CURRENCY_CODE_LENGTH:
        raise ValidationError("Currency code must be 3 characters.", code="currency_length")
    if not _CURRENCY_CODE_RE.match(value):
        raise ValidationError("Currency code must be three uppercase letters.", code="currency_format")


def validate_timezone(value):
    if not value:
        return value
    if not _TIMEZONE_RE.match(value):
        raise ValidationError("Timezone format is invalid.", code="timezone_format")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(value)
    except Exception:
        raise ValidationError("Timezone is not recognized.", code="timezone_unknown")


def validate_hostname(value):
    if not value:
        return value
    if not _HOSTNAME_RE.match(value.lower()):
        raise ValidationError("Hostname format is invalid.", code="hostname_format")


def validate_role(value):
    if not value:
        return value
    from apps.common.constants import UserRole
    if value not in UserRole.values:
        raise ValidationError("Role is not valid.", code="invalid_role")

def validate_member_capacity(current: int, maximum: int):
    if current < 0 or maximum < 0:
        raise ValidationError("Capacity values cannot be negative.", code="capacity_negative")
    if current >= maximum:
        raise ValidationError("Member capacity has been reached.", code="capacity_reached")