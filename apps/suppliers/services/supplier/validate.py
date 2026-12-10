# apps/suppliers/services/supplier/validate.py

from apps.suppliers.constants import (
    SUPPLIER_CODE_PREFIX,
    SUPPLIER_CODE_SEQUENCE_PADDING,
    SupplierSettingKey,
    SupplierStatus,
)
from apps.suppliers.exceptions import (
    SupplierCategoryNotFoundError,
    SupplierCodeConflictError,
    SupplierNameConflictError,
    SupplierSlugConflictError,
    SupplierValidationError,
)
from apps.suppliers.models import Supplier, SupplierCategory, SupplierSetting
from apps.suppliers.services.helpers import (
    normalize_code,
    normalize_slug_value,
)
from apps.suppliers.validators import (
    normalize_slug,
    validate_supplier_custom_fields,
    validate_supplier_email,
    validate_supplier_name,
    validate_supplier_tags,
)

__all__ = [
    "ensure_supplier_code_available",
    "ensure_supplier_name_available",
    "ensure_supplier_slug_available",
    "resolve_supplier_code",
    "validate_supplier_categories",
    "validate_supplier_payload",
    "validate_supplier_settings_compliance",
]


def ensure_supplier_code_available(*, tenant, code, exclude_id=None):
    if not code:
        raise SupplierValidationError(details={"reason": "code_required"})
    normalized = normalize_code(code)
    qs = Supplier.objects.for_tenant(tenant).active().with_code(normalized)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierCodeConflictError(details={"code": normalized})
    return normalized


def ensure_supplier_name_available(*, tenant, name, exclude_id=None):
    if not name:
        raise SupplierValidationError(details={"reason": "name_required"})
    cleaned = validate_supplier_name(name)
    qs = Supplier.objects.for_tenant(tenant).active().with_name(cleaned)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierNameConflictError(details={"name": cleaned})
    return cleaned


def ensure_supplier_slug_available(*, tenant, slug, exclude_id=None):
    if not slug:
        return None
    normalized = normalize_slug_value(slug)
    qs = Supplier.objects.for_tenant(tenant).active().filter(slug=normalized)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierSlugConflictError(details={"slug": normalized})
    return normalized


def resolve_supplier_code(*, tenant, name):
    if not name:
        raise SupplierValidationError(details={"reason": "name_required_for_code"})
    auto_generate = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.AUTO_GENERATE_CODE, default=False)
    if not auto_generate:
        raise SupplierValidationError(details={"reason": "code_required"})
    prefix = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.CODE_PREFIX, default=SUPPLIER_CODE_PREFIX) or SUPPLIER_CODE_PREFIX
    padding = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.CODE_SEQUENCE_PADDING, default=SUPPLIER_CODE_SEQUENCE_PADDING) or SUPPLIER_CODE_SEQUENCE_PADDING
    try:
        padding = int(padding)
    except (TypeError, ValueError):
        padding = SUPPLIER_CODE_SEQUENCE_PADDING
    base = f"{prefix}-"
    existing = Supplier.objects.for_tenant(tenant).filter(code__istartswith=base)
    used_numbers = set()
    for code in existing.values_list("code", flat=True):
        suffix = code[len(base):]
        if suffix.isdigit():
            used_numbers.add(int(suffix))
    next_number = 1
    while next_number in used_numbers:
        next_number += 1
    return f"{base}{str(next_number).zfill(padding)}"


def validate_supplier_categories(*, tenant, category_ids):
    if not category_ids:
        return []
    category_ids = list(category_ids)
    categories = SupplierCategory.objects.for_tenant(tenant).active().filter(pk__in=category_ids)
    if categories.count() != len(set(category_ids)):
        raise SupplierCategoryNotFoundError(details={"category_ids": category_ids})
    return list(categories)


def validate_supplier_payload(*, tenant, payload, instance=None, require_code=True):
    data = dict(payload or {})
    name = validate_supplier_name(data.get("name") or getattr(instance, "name", ""))
    ensure_supplier_name_available(tenant=tenant, name=name, exclude_id=getattr(instance, "pk", None))
    data["name"] = name
    if data.get("legal_name"):
        data["legal_name"] = str(data["legal_name"]).strip()
    else:
        data["legal_name"] = name
    slug = data.get("slug") or normalize_slug(name)
    data["slug"] = ensure_supplier_slug_available(tenant=tenant, slug=slug, exclude_id=getattr(instance, "pk", None))
    code = data.get("code") or (getattr(instance, "code", None) if instance is not None else None)
    if not code and require_code:
        code = resolve_supplier_code(tenant=tenant, name=name)
    if code:
        data["code"] = ensure_supplier_code_available(tenant=tenant, code=code, exclude_id=getattr(instance, "pk", None))
    if data.get("email"):
        data["email"] = validate_supplier_email(data["email"])
    if "tags" in data:
        data["tags"] = validate_supplier_tags(data["tags"])
    if "custom_fields" in data:
        data["custom_fields"] = validate_supplier_custom_fields(data["custom_fields"])
    return data


def validate_supplier_settings_compliance(*, tenant, payload, instance=None):
    errors = {}
    require_tax_id = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.REQUIRE_TAX_ID, default=False)
    if require_tax_id and not (payload.get("tax_id") or getattr(instance, "tax_id", None)):
        errors["tax_id"] = "Tax ID is required by tenant policy."
    require_primary_contact = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.REQUIRE_PRIMARY_CONTACT, default=False)
    if require_primary_contact and instance is not None:
        if not instance.contacts.active().primary().exists():
            errors["primary_contact"] = "A primary contact is required by tenant policy."
    require_billing_address = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.REQUIRE_BILLING_ADDRESS, default=False)
    if require_billing_address and instance is not None:
        from apps.suppliers.constants import SupplierAddressType
        if not instance.addresses.active().default_for_type(SupplierAddressType.BILLING).exists():
            errors["billing_address"] = "A billing address is required by tenant policy."
    if errors:
        raise SupplierValidationError(details={"reason": "settings_compliance", "errors": errors})
    return True