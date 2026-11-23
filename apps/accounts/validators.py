import re
from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator as DjangoEmailValidator
from django.utils.translation import gettext_lazy as _

from apps.accounts.constants import AVATAR_ALLOWED_EXTENSIONS, AVATAR_ALLOWED_MIME_TYPES, AVATAR_MAX_SIZE_BYTES, PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH, USERNAME_MAX_LENGTH, USERNAME_MIN_LENGTH, USERNAME_PATTERN

USERNAME_REGEX = re.compile(USERNAME_PATTERN)
PHONE_REGEX = re.compile(r"^\+?[1-9]\d{6,14}$")
SLUG_REGEX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX_COLOR_REGEX = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")
API_KEY_REGEX = re.compile(r"^[A-Za-z0-9_\-]{16,128}$")
TOTP_SECRET_REGEX = re.compile(r"^[A-Z2-7]+=*$")
BACKUP_CODE_REGEX = re.compile(r"^[A-Z0-9]{4,16}$")
TIMEZONE_REGEX = re.compile(r"^[A-Za-z_]+/[A-Za-z_]+$")
LOCALE_REGEX = re.compile(r"^[a-z]{2}(?:-[A-Z]{2})?$")
CURRENCY_REGEX = re.compile(r"^[A-Z]{3}$")


def validate_username(value):
    if not isinstance(value, str):
        raise ValidationError(_("Username must be a string."), code="invalid_username")
    if len(value) < USERNAME_MIN_LENGTH:
        raise ValidationError(_("Username must be at least %(min)d characters.") % {"min": USERNAME_MIN_LENGTH}, code="username_too_short")
    if len(value) > USERNAME_MAX_LENGTH:
        raise ValidationError(_("Username must be at most %(max)d characters.") % {"max": USERNAME_MAX_LENGTH}, code="username_too_long")
    if not USERNAME_REGEX.match(value):
        raise ValidationError(_("Username may only contain letters, numbers and underscores."), code="username_invalid_chars")
    if value[0].isdigit() or value[0] == "_":
        raise ValidationError(_("Username must start with a letter."), code="username_invalid_start")
    if "__" in value:
        raise ValidationError(_("Username may not contain consecutive underscores."), code="username_consecutive_underscores")
    reserved = {"admin", "root", "system", "support", "stockflow", "api", "null", "undefined", "anonymous"}
    if value.lower() in reserved:
        raise ValidationError(_("Username '%(value)s' is reserved.") % {"value": value}, code="username_reserved")
    return value


def validate_email(value):
    DjangoEmailValidator()(value)
    return value.lower().strip()


def validate_phone_number(value):
    if not value:
        return value
    cleaned = value.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if not PHONE_REGEX.match(cleaned):
        raise ValidationError(_("Enter a valid phone number in E.164 format."), code="invalid_phone")
    return cleaned


def validate_slug(value):
    if not isinstance(value, str) or not SLUG_REGEX.match(value):
        raise ValidationError(_("Enter a valid slug (lowercase letters, numbers and hyphens)."), code="invalid_slug")
    return value


def validate_password_strength(value):
    if not isinstance(value, str):
        raise ValidationError(_("Password must be a string."), code="invalid_password")
    if len(value) < PASSWORD_MIN_LENGTH:
        raise ValidationError(_("Password must be at least %(min)d characters.") % {"min": PASSWORD_MIN_LENGTH}, code="password_too_short")
    if len(value) > PASSWORD_MAX_LENGTH:
        raise ValidationError(_("Password must be at most %(max)d characters.") % {"max": PASSWORD_MAX_LENGTH}, code="password_too_long")
    if value.lower() == value:
        raise ValidationError(_("Password must contain at least one uppercase letter."), code="password_no_uppercase")
    if value.upper() == value:
        raise ValidationError(_("Password must contain at least one lowercase letter."), code="password_no_lowercase")
    if not any(char.isdigit() for char in value):
        raise ValidationError(_("Password must contain at least one digit."), code="password_no_digit")
    if not any(not char.isalnum() for char in value):
        raise ValidationError(_("Password must contain at least one special character."), code="password_no_special")
    if any(char.isspace() for char in value):
        raise ValidationError(_("Password must not contain whitespace."), code="password_whitespace")
    return value


def validate_password_not_similar_to_user(value, user=None):
    if user is None:
        return value
    identifiers = [getattr(user, "username", "") or "", getattr(user, "email", "") or "", getattr(user, "first_name", "") or "", getattr(user, "last_name", "") or ""]
    lowered = value.lower()
    for identifier in identifiers:
        if identifier and len(identifier) >= 3 and identifier.lower() in lowered:
            raise ValidationError(_("Password is too similar to your personal information."), code="password_too_similar")
    return value


def validate_hex_color(value):
    if not HEX_COLOR_REGEX.match(value):
        raise ValidationError(_("Enter a valid hex color."), code="invalid_hex_color")
    return value


def validate_timezone(value):
    if not TIMEZONE_REGEX.match(value):
        raise ValidationError(_("Enter a valid IANA timezone."), code="invalid_timezone")
    return value


def validate_locale(value):
    if not LOCALE_REGEX.match(value):
        raise ValidationError(_("Enter a valid locale (e.g. en, en-US)."), code="invalid_locale")
    return value


def validate_currency(value):
    if not CURRENCY_REGEX.match(value):
        raise ValidationError(_("Enter a valid ISO 4217 currency code."), code="invalid_currency")
    return value


def validate_api_key_format(value):
    if not API_KEY_REGEX.match(value):
        raise ValidationError(_("Enter a valid API key."), code="invalid_api_key")
    return value


def validate_totp_secret(value):
    if not TOTP_SECRET_REGEX.match(value):
        raise ValidationError(_("Enter a valid TOTP secret."), code="invalid_totp_secret")
    return value


def validate_backup_code(value):
    if not BACKUP_CODE_REGEX.match(value):
        raise ValidationError(_("Enter a valid backup code."), code="invalid_backup_code")
    return value


def validate_avatar_size(value):
    if value.size > AVATAR_MAX_SIZE_BYTES:
        raise ValidationError(_("Avatar must not exceed %(mb)d MB.") % {"mb": AVATAR_MAX_SIZE_BYTES // (1024 * 1024)}, code="avatar_too_large")
    return value


def validate_avatar_extension(value):
    name = getattr(value, "name", "") or ""
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension not in AVATAR_ALLOWED_EXTENSIONS:
        raise ValidationError(_("Avatar must be one of: %(exts)s.") % {"exts": ", ".join(AVATAR_ALLOWED_EXTENSIONS)}, code="avatar_invalid_extension")
    return value


def validate_avatar_mime_type(value):
    content_type = getattr(value, "content_type", "") or ""
    if content_type not in AVATAR_ALLOWED_MIME_TYPES:
        raise ValidationError(_("Avatar must be one of: %(types)s.") % {"types": ", ".join(AVATAR_ALLOWED_MIME_TYPES)}, code="avatar_invalid_mime")
    return value


def validate_no_null_bytes(value):
    if isinstance(value, str) and "\x00" in value:
        raise ValidationError(_("Input must not contain null bytes."), code="null_bytes")
    return value


def validate_safe_url(value):
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https"):
        raise ValidationError(_("Enter a valid URL."), code="invalid_url_scheme")
    if not parsed.netloc:
        raise ValidationError(_("Enter a valid URL."), code="invalid_url_host")
    return value