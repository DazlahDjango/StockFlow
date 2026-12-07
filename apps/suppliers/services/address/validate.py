# apps/suppliers/services/address/validate.py

from apps.suppliers.constants import SupplierAddressType, SupplierQuotaKey, SupplierSettingKey
from apps.suppliers.exceptions import (
    SupplierAddressConflictError,
    SupplierAddressDefaultConflictError,
    SupplierAddressNotFoundError,
    SupplierQuotaExceededError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierAddress, SupplierQuota, SupplierSetting
from apps.suppliers.validators import (
    validate_address_city,
    validate_address_country,
    validate_address_line,
    validate_address_phone,
    validate_address_postal_code,
    validate_address_state,
)

__all__ = [
    "validate_address_default_transition",
    "validate_address_payload",
    "validate_supplier_address_quota",
]


def validate_supplier_address_quota(*, tenant, supplier):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required"})
    if not SupplierQuota.objects.has_capacity(tenant, SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER, increment=1):
        raise SupplierQuotaExceededError(details={"key": SupplierQuotaKey.MAX_ADDRESSES_PER_SUPPLIER, "supplier_id": str(supplier.pk)})
    return True


def validate_address_payload(*, tenant, supplier, payload, instance=None):
    data = dict(payload or {})
    data["line1"] = validate_address_line(data.get("line1") or getattr(instance, "line1", ""))
    data["city"] = validate_address_city(data.get("city") or getattr(instance, "city", ""))
    data["country"] = validate_address_country(data.get("country") or getattr(instance, "country", ""))
    if data.get("state"):
        data["state"] = validate_address_state(data["state"])
    if data.get("postal_code"):
        data["postal_code"] = validate_address_postal_code(data["postal_code"])
    if data.get("phone"):
        data["phone"] = validate_address_phone(data["phone"])
    address_type = data.get("address_type") or getattr(instance, "address_type", SupplierAddressType.BILLING)
    if address_type not in SupplierAddressType.values:
        raise SupplierValidationError(details={"reason": "invalid_address_type", "address_type": address_type})
    data["address_type"] = address_type
    return data


def validate_address_default_transition(*, tenant, supplier, address, make_default):
    if supplier is None:
        raise SupplierAddressNotFoundError(details={"reason": "supplier_required"})
    if address is None:
        raise SupplierAddressNotFoundError(details={"reason": "address_required"})
    if address.supplier_id != supplier.pk:
        raise SupplierAddressConflictError(details={"reason": "supplier_mismatch"})
    if not make_default:
        return True
    existing = SupplierAddress.objects.for_tenant(tenant).active_for_supplier(supplier).default_for_type(address.address_type).exclude(pk=address.pk)
    if existing.exists():
        raise SupplierAddressDefaultConflictError(details={"supplier_id": str(supplier.pk), "address_type": address.address_type})
    return True