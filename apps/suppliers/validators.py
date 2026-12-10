# apps/suppliers/validators.py

import re
import unicodedata
from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, URLValidator
from django.utils import timezone

from apps.suppliers.constants import (
    SUPPLIER_ADDRESS_CITY_MAX_LENGTH,
    SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH,
    SUPPLIER_ADDRESS_LABEL_MAX_LENGTH,
    SUPPLIER_ADDRESS_LINE_MAX_LENGTH,
    SUPPLIER_ADDRESS_PHONE_MAX_LENGTH,
    SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH,
    SUPPLIER_ADDRESS_STATE_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH,
    SUPPLIER_BANK_BRANCH_MAX_LENGTH,
    SUPPLIER_BANK_CURRENCY_MAX_LENGTH,
    SUPPLIER_BANK_IBAN_MAX_LENGTH,
    SUPPLIER_BANK_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ROUTING_MAX_LENGTH,
    SUPPLIER_BANK_SWIFT_MAX_LENGTH,
    SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_CATEGORY_NAME_MAX_LENGTH,
    SUPPLIER_CODE_MAX_LENGTH,
    SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH,
    SUPPLIER_CONTACT_EMAIL_MAX_LENGTH,
    SUPPLIER_CONTACT_MOBILE_MAX_LENGTH,
    SUPPLIER_CONTACT_NAME_MAX_LENGTH,
    SUPPLIER_CONTACT_NOTES_MAX_LENGTH,
    SUPPLIER_CONTACT_PHONE_MAX_LENGTH,
    SUPPLIER_CONTACT_TITLE_MAX_LENGTH,
    SUPPLIER_COUNTRY_MAX_LENGTH,
    SUPPLIER_CURRENCY_MAX_LENGTH,
    SUPPLIER_CUSTOM_FIELD_KEY_MAX_LENGTH,
    SUPPLIER_CUSTOM_FIELD_VALUE_MAX_LENGTH,
    SUPPLIER_CUSTOM_FIELDS_MAX_COUNT,
    SUPPLIER_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS,
    SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH,
    SUPPLIER_DOCUMENT_MAX_SIZE_MB,
    SUPPLIER_DOCUMENT_MIME_MAX_LENGTH,
    SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH,
    SUPPLIER_EMAIL_MAX_LENGTH,
    SUPPLIER_LANGUAGE_MAX_LENGTH,
    SUPPLIER_LEGAL_NAME_MAX_LENGTH,
    SUPPLIER_NAME_MAX_LENGTH,
    SUPPLIER_NOTE_BODY_MAX_LENGTH,
    SUPPLIER_NOTE_TITLE_MAX_LENGTH,
    SUPPLIER_NOTES_MAX_LENGTH,
    SUPPLIER_PHONE_MAX_LENGTH,
    SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH,
    SUPPLIER_SLUG_MAX_LENGTH,
    SUPPLIER_TAG_MAX_LENGTH,
    SUPPLIER_TAGS_MAX_COUNT,
    SUPPLIER_TAX_ID_MAX_LENGTH,
    SUPPLIER_TIMEZONE_MAX_LENGTH,
    SUPPLIER_VAT_NUMBER_MAX_LENGTH,
    SUPPLIER_WEBSITE_MAX_LENGTH,
    ISO_4217_CURRENCIES,
)

EMAIL_VALIDATOR = EmailValidator()
URL_VALIDATOR = URLValidator(schemes=["http", "https"])

SUPPLIER_CODE_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9_\-]*$")
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PHONE_PATTERN = re.compile(r"^\+?[0-9 ()\-]{6,32}$")
MOBILE_PATTERN = re.compile(r"^\+?[0-9 ()\-]{6,32}$")
TAX_ID_PATTERN = re.compile(r"^[A-Za-z0-9\-\.\/]{2,64}$")
REGISTRATION_PATTERN = re.compile(r"^[A-Za-z0-9\-\.\/ ]{2,64}$")
VAT_PATTERN = re.compile(r"^[A-Za-z0-9\-\.\/]{2,64}$")
BANK_ACCOUNT_NUMBER_PATTERN = re.compile(r"^[A-Za-z0-9\- ]{4,64}$")
IBAN_PATTERN = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Za-z0-9]{11,30}$")
SWIFT_PATTERN = re.compile(r"^[A-Z0-9]{8}([A-Z0-9]{3})?$")
ROUTING_PATTERN = re.compile(r"^[A-Za-z0-9\-]{4,32}$")
CURRENCY_PATTERN = re.compile(r"^[A-Z]{3}$")
COUNTRY_PATTERN = re.compile(r"^[A-Z]{2}$")
TAG_PATTERN = re.compile(r"^[A-Za-z0-9 _\-]{1,32}$")
CUSTOM_FIELD_KEY_PATTERN = re.compile(r"^[a-z0-9_]{1,64}$")
COLOR_HEX_PATTERN = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")
CONTROL_CHARS_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def validate_supplier_name(value):
    text = _clean_text(value, SUPPLIER_NAME_MAX_LENGTH, field="name")
    if len(text) < 2:
        raise ValidationError("Supplier name must be at least 2 characters long.")
    if not any(ch.isalpha() for ch in text):
        raise ValidationError("Supplier name must contain at least one letter.")
    return text


def validate_supplier_legal_name(value):
    return _clean_text(value, SUPPLIER_LEGAL_NAME_MAX_LENGTH, field="legal_name")


def validate_supplier_code(value):
    text = _clean_text(value, SUPPLIER_CODE_MAX_LENGTH, field="code").upper()
    if not SUPPLIER_CODE_PATTERN.match(text):
        raise ValidationError("Supplier code must contain only uppercase letters, digits, hyphens or underscores and start with an alphanumeric character.")
    return text


def validate_supplier_slug(value):
    text = _clean_text(value, SUPPLIER_SLUG_MAX_LENGTH, field="slug").lower()
    if not SLUG_PATTERN.match(text):
        raise ValidationError("Supplier slug must be lowercase alphanumeric segments separated by hyphens.")
    return text


def validate_supplier_email(value):
    text = _clean_text(value, SUPPLIER_EMAIL_MAX_LENGTH, field="email").lower()
    EMAIL_VALIDATOR(text)
    return text


def validate_supplier_contact_email(value):
    text = _clean_text(value, SUPPLIER_CONTACT_EMAIL_MAX_LENGTH, field="email").lower()
    EMAIL_VALIDATOR(text)
    return text


def validate_supplier_phone(value):
    text = _clean_text(value, SUPPLIER_PHONE_MAX_LENGTH, field="phone")
    if not PHONE_PATTERN.match(text):
        raise ValidationError("Supplier phone number contains invalid characters.")
    return text


def validate_supplier_mobile(value):
    text = _clean_text(value, SUPPLIER_CONTACT_MOBILE_MAX_LENGTH, field="mobile")
    if not MOBILE_PATTERN.match(text):
        raise ValidationError("Supplier mobile number contains invalid characters.")
    return text


def validate_contact_phone(value):
    text = _clean_text(value, SUPPLIER_CONTACT_PHONE_MAX_LENGTH, field="phone")
    if not PHONE_PATTERN.match(text):
        raise ValidationError("Contact phone number contains invalid characters.")
    return text


def validate_address_phone(value):
    text = _clean_text(value, SUPPLIER_ADDRESS_PHONE_MAX_LENGTH, field="phone")
    if not PHONE_PATTERN.match(text):
        raise ValidationError("Address phone number contains invalid characters.")
    return text


def validate_supplier_website(value):
    text = _clean_text(value, SUPPLIER_WEBSITE_MAX_LENGTH, field="website")
    if not text:
        return text
    if not text.startswith(("http://", "https://")):
        text = f"https://{text}"
    URL_VALIDATOR(text)
    parsed = urlparse(text)
    if not parsed.netloc:
        raise ValidationError("Supplier website must include a valid host.")
    return text


def validate_supplier_tax_id(value):
    text = _clean_text(value, SUPPLIER_TAX_ID_MAX_LENGTH, field="tax_id").upper()
    if text and not TAX_ID_PATTERN.match(text):
        raise ValidationError("Supplier tax ID contains invalid characters.")
    return text


def validate_supplier_registration_number(value):
    text = _clean_text(value, SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH, field="registration_number").upper()
    if text and not REGISTRATION_PATTERN.match(text):
        raise ValidationError("Supplier registration number contains invalid characters.")
    return text


def validate_supplier_vat_number(value):
    text = _clean_text(value, SUPPLIER_VAT_NUMBER_MAX_LENGTH, field="vat_number").upper()
    if text and not VAT_PATTERN.match(text):
        raise ValidationError("Supplier VAT number contains invalid characters.")
    return text


def validate_supplier_currency(value):
    text = _clean_text(value, SUPPLIER_CURRENCY_MAX_LENGTH, field="currency").upper()
    if not CURRENCY_PATTERN.match(text):
        raise ValidationError("Currency must be a 3-letter ISO 4217 code.")
    if text not in ISO_4217_CURRENCIES:
        raise ValidationError(f"'{text}' is not a recognized ISO 4217 currency code.")
    return text


def validate_supplier_country(value):
    text = _clean_text(value, SUPPLIER_COUNTRY_MAX_LENGTH, field="country").upper()
    if not COUNTRY_PATTERN.match(text):
        raise ValidationError("Country must be a 2-letter ISO 3166-1 alpha-2 code.")
    return text


def validate_supplier_language(value):
    return _clean_text(value, SUPPLIER_LANGUAGE_MAX_LENGTH, field="language").lower()


def validate_supplier_timezone(value):
    return _clean_text(value, SUPPLIER_TIMEZONE_MAX_LENGTH, field="timezone")


def validate_supplier_description(value):
    return _clean_text(value, SUPPLIER_DESCRIPTION_MAX_LENGTH, field="description", allow_empty=True)


def validate_supplier_notes(value):
    return _clean_text(value, SUPPLIER_NOTES_MAX_LENGTH, field="notes", allow_empty=True)


def validate_supplier_tags(value):
    if value is None:
        return []
    if not isinstance(value, (list, tuple)):
        raise ValidationError("Tags must be a list of strings.")
    if len(value) > SUPPLIER_TAGS_MAX_COUNT:
        raise ValidationError(f"A supplier may have at most {SUPPLIER_TAGS_MAX_COUNT} tags.")
    seen = set()
    cleaned = []
    for tag in value:
        text = _clean_text(tag, SUPPLIER_TAG_MAX_LENGTH, field="tag").strip()
        if not TAG_PATTERN.match(text):
            raise ValidationError(f"Tag '{text}' contains invalid characters.")
        lowered = text.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        cleaned.append(text)
    return cleaned


def validate_supplier_custom_fields(value):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValidationError("Custom fields must be a dictionary.")
    if len(value) > SUPPLIER_CUSTOM_FIELDS_MAX_COUNT:
        raise ValidationError(f"A supplier may have at most {SUPPLIER_CUSTOM_FIELDS_MAX_COUNT} custom fields.")
    cleaned = {}
    for key, raw in value.items():
        field_key = _clean_text(key, SUPPLIER_CUSTOM_FIELD_KEY_MAX_LENGTH, field="custom_field_key").lower()
        if not CUSTOM_FIELD_KEY_PATTERN.match(field_key):
            raise ValidationError(f"Custom field key '{field_key}' must be lowercase alphanumeric with underscores.")
        field_value = _clean_text(str(raw), SUPPLIER_CUSTOM_FIELD_VALUE_MAX_LENGTH, field="custom_field_value", allow_empty=True)
        cleaned[field_key] = field_value
    return cleaned


def validate_contact_name(value):
    text = _clean_text(value, SUPPLIER_CONTACT_NAME_MAX_LENGTH, field="name")
    if len(text) < 2:
        raise ValidationError("Contact name must be at least 2 characters long.")
    return text


def validate_contact_title(value):
    return _clean_text(value, SUPPLIER_CONTACT_TITLE_MAX_LENGTH, field="title", allow_empty=True)


def validate_contact_department(value):
    return _clean_text(value, SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH, field="department", allow_empty=True)


def validate_contact_notes(value):
    return _clean_text(value, SUPPLIER_CONTACT_NOTES_MAX_LENGTH, field="notes", allow_empty=True)


def validate_address_label(value):
    return _clean_text(value, SUPPLIER_ADDRESS_LABEL_MAX_LENGTH, field="label", allow_empty=True)


def validate_address_line(value):
    return _clean_text(value, SUPPLIER_ADDRESS_LINE_MAX_LENGTH, field="line")


def validate_address_city(value):
    return _clean_text(value, SUPPLIER_ADDRESS_CITY_MAX_LENGTH, field="city")


def validate_address_state(value):
    return _clean_text(value, SUPPLIER_ADDRESS_STATE_MAX_LENGTH, field="state", allow_empty=True)


def validate_address_postal_code(value):
    return _clean_text(value, SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH, field="postal_code", allow_empty=True)


def validate_address_country(value):
    text = _clean_text(value, SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH, field="country").upper()
    if not COUNTRY_PATTERN.match(text):
        raise ValidationError("Address country must be a 2-letter ISO 3166-1 alpha-2 code.")
    return text


def validate_document_title(value):
    return _clean_text(value, SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH, field="title")


def validate_document_file_name(value):
    return _clean_text(value, SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH, field="file_name")


def validate_document_mime_type(value):
    return _clean_text(value, SUPPLIER_DOCUMENT_MIME_MAX_LENGTH, field="mime_type")


def validate_document_extension(value):
    text = _clean_text(value, 16, field="extension").lower().lstrip(".")
    if text not in SUPPLIER_DOCUMENT_ALLOWED_EXTENSIONS:
        raise ValidationError(f"Document extension '{text}' is not allowed.")
    return text


def validate_document_size(size):
    if size is None or size <= 0:
        raise ValidationError("Document size must be greater than zero.")
    max_bytes = SUPPLIER_DOCUMENT_MAX_SIZE_MB * 1024 * 1024
    if size > max_bytes:
        raise ValidationError(f"Document size must not exceed {SUPPLIER_DOCUMENT_MAX_SIZE_MB} MB.")
    return size


def validate_document_expiry(value, *, allow_past=False):
    if value is None:
        return value
    if not allow_past and value < timezone.now().date():
        raise ValidationError("Document expiry date must be in the future.")
    return value


def validate_category_name(value):
    text = _clean_text(value, SUPPLIER_CATEGORY_NAME_MAX_LENGTH, field="name")
    if len(text) < 2:
        raise ValidationError("Category name must be at least 2 characters long.")
    return text


def validate_category_slug(value):
    text = _clean_text(value, 128, field="slug").lower()
    if not SLUG_PATTERN.match(text):
        raise ValidationError("Category slug must be lowercase alphanumeric segments separated by hyphens.")
    return text


def validate_category_description(value):
    return _clean_text(value, SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH, field="description", allow_empty=True)


def validate_bank_account_name(value):
    return _clean_text(value, SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH, field="account_name")


def validate_bank_account_holder(value):
    return _clean_text(value, SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH, field="account_holder")


def validate_bank_account_number(value):
    text = _clean_text(value, SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH, field="account_number")
    if not BANK_ACCOUNT_NUMBER_PATTERN.match(text):
        raise ValidationError("Bank account number contains invalid characters.")
    return text


def validate_bank_name(value):
    return _clean_text(value, SUPPLIER_BANK_NAME_MAX_LENGTH, field="bank_name", allow_empty=True)


def validate_bank_branch(value):
    return _clean_text(value, SUPPLIER_BANK_BRANCH_MAX_LENGTH, field="branch", allow_empty=True)


def validate_bank_swift(value):
    text = _clean_text(value, SUPPLIER_BANK_SWIFT_MAX_LENGTH, field="swift", allow_empty=True).upper()
    if text and not SWIFT_PATTERN.match(text):
        raise ValidationError("SWIFT/BIC code is invalid.")
    return text


def validate_bank_iban(value):
    text = _clean_text(value, SUPPLIER_BANK_IBAN_MAX_LENGTH, field="iban", allow_empty=True).replace(" ", "").upper()
    if text and not IBAN_PATTERN.match(text):
        raise ValidationError("IBAN is invalid.")
    return text


def validate_bank_routing(value):
    text = _clean_text(value, SUPPLIER_BANK_ROUTING_MAX_LENGTH, field="routing", allow_empty=True).upper()
    if text and not ROUTING_PATTERN.match(text):
        raise ValidationError("Bank routing number contains invalid characters.")
    return text


def validate_bank_currency(value):
    text = _clean_text(value, SUPPLIER_BANK_CURRENCY_MAX_LENGTH, field="currency").upper()
    if not CURRENCY_PATTERN.match(text):
        raise ValidationError("Bank account currency must be a 3-letter ISO 4217 code.")
    return text


def validate_note_title(value):
    return _clean_text(value, SUPPLIER_NOTE_TITLE_MAX_LENGTH, field="title")


def validate_note_body(value):
    text = _clean_text(value, SUPPLIER_NOTE_BODY_MAX_LENGTH, field="body")
    if len(text) < 1:
        raise ValidationError("Note body must not be empty.")
    return text


def mask_sensitive_value(value, *, visible=4):
    if value is None:
        return ""
    text = str(value)
    if len(text) <= visible:
        return "*" * len(text)
    return "*" * (len(text) - visible) + text[-visible:]


def normalize_text(value):
    if value is None:
        return ""
    normalized = unicodedata.normalize("NFKC", str(value))
    return CONTROL_CHARS_PATTERN.sub("", normalized).strip()


def normalize_slug(value):
    text = normalize_text(value).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


def _clean_text(value, max_length, *, field, allow_empty=False):
    text = normalize_text(value)
    if not text and not allow_empty:
        raise ValidationError(f"{field.replace('_', ' ').capitalize()} must not be empty.")
    if len(text) > max_length:
        raise ValidationError(f"{field.replace('_', ' ').capitalize()} must not exceed {max_length} characters.")
    return text