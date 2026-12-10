# apps/suppliers/tests/unit/test_validators.py

import pytest
from django.core.exceptions import ValidationError

from apps.suppliers.validators import (
    normalize_slug,
    validate_supplier_code,
    validate_supplier_country,
    validate_supplier_currency,
    validate_supplier_email,
    validate_supplier_name,
    validate_supplier_tags,
)

__all__ = [
    "test_validate_supplier_name_requires_two_chars",
    "test_validate_supplier_code_uppercases",
    "test_validate_supplier_code_rejects_invalid",
    "test_validate_supplier_email_lowercases",
    "test_validate_supplier_tags_dedupes",
    "test_validate_supplier_currency_requires_iso",
    "test_validate_supplier_country_requires_iso",
    "test_normalize_slug_converts",
]


def test_validate_supplier_name_requires_two_chars():
    with pytest.raises(ValidationError):
        validate_supplier_name("A")
    assert validate_supplier_name("Acme") == "Acme"


def test_validate_supplier_code_uppercases():
    assert validate_supplier_code("sup-001") == "SUP-001"


def test_validate_supplier_code_rejects_invalid():
    with pytest.raises(ValidationError):
        validate_supplier_code("@invalid")


def test_validate_supplier_email_lowercases():
    assert validate_supplier_email("Vendor@Example.COM") == "vendor@example.com"


def test_validate_supplier_tags_dedupes():
    result = validate_supplier_tags(["VIP", "vip", "supplier"])
    assert result == ["VIP", "supplier"]


def test_validate_supplier_currency_requires_iso():
    with pytest.raises(ValidationError):
        validate_supplier_currency("KSH")
    assert validate_supplier_currency("kes") == "KES"


def test_validate_supplier_country_requires_iso():
    with pytest.raises(ValidationError):
        validate_supplier_country("KENYA")
    assert validate_supplier_country("ke") == "KE"


def test_normalize_slug_converts():
    assert normalize_slug("Acme Corporation Ltd.") == "acme-corporation-ltd"