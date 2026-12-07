# apps/suppliers/services/contact/validate.py

from apps.suppliers.constants import SupplierContactRole, SupplierQuotaKey, SupplierSettingKey
from apps.suppliers.exceptions import (
    SupplierContactConflictError,
    SupplierContactPrimaryConflictError,
    SupplierContactNotFoundError,
    SupplierContactDeleteProtectedError,
    SupplierValidationError,
)
from apps.suppliers.models import SupplierContact, SupplierQuota, SupplierSetting
from apps.suppliers.services.helpers import normalize_email
from apps.suppliers.validators import (
    validate_contact_name,
    validate_contact_phone,
    validate_supplier_contact_email,
    validate_supplier_mobile,
)

__all__ = [
    "ensure_contact_email_unique",
    "validate_contact_payload",
    "validate_primary_contact_transition",
    "validate_supplier_contact_quota",
]


def validate_supplier_contact_quota(*, tenant, supplier):
    if supplier is None:
        raise SupplierValidationError(details={"reason": "supplier_required"})
    if not SupplierQuota.objects.has_capacity(tenant, SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER, increment=1):
        from apps.suppliers.exceptions import SupplierQuotaExceededError
        raise SupplierQuotaExceededError(details={"key": SupplierQuotaKey.MAX_CONTACTS_PER_SUPPLIER, "supplier_id": str(supplier.pk)})
    return True


def ensure_contact_email_unique(*, tenant, supplier, email, exclude_id=None):
    if not email:
        return None
    normalized = normalize_email(email)
    qs = SupplierContact.objects.for_tenant(tenant).active().with_email(normalized)
    if supplier is not None:
        qs = qs.for_supplier(supplier)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    if qs.exists():
        raise SupplierContactConflictError(details={"email": normalized, "supplier_id": str(supplier.pk) if supplier else None})
    return normalized


def validate_contact_payload(*, tenant, supplier, payload, instance=None):
    data = dict(payload or {})
    name = validate_contact_name(data.get("name") or getattr(instance, "name", ""))
    data["name"] = name
    if data.get("email"):
        data["email"] = validate_supplier_contact_email(data["email"])
        ensure_contact_email_unique(
            tenant=tenant,
            supplier=supplier,
            email=data["email"],
            exclude_id=getattr(instance, "pk", None),
        )
    if data.get("phone"):
        data["phone"] = validate_contact_phone(data["phone"])
    if data.get("mobile"):
        data["mobile"] = validate_supplier_mobile(data["mobile"])
    if "role" in data and data["role"] not in SupplierContactRole.values:
        raise SupplierValidationError(details={"reason": "invalid_role", "role": data["role"]})
    return data


def validate_primary_contact_transition(*, tenant, supplier, contact, make_primary):
    if supplier is None:
        raise SupplierContactNotFoundError(details={"reason": "supplier_required"})
    if contact is None:
        raise SupplierContactNotFoundError(details={"reason": "contact_required"})
    if contact.supplier_id != supplier.pk:
        raise SupplierContactConflictError(details={"reason": "supplier_mismatch"})
    if not make_primary:
        return True
    allow_multiple = SupplierSetting.objects.get_value(tenant, SupplierSettingKey.ALLOW_MULTIPLE_PRIMARY_CONTACTS, default=False)
    if allow_multiple:
        return True
    existing = SupplierContact.objects.for_tenant(tenant).active().for_supplier(supplier).primary().exclude(pk=contact.pk)
    if existing.exists():
        raise SupplierContactPrimaryConflictError(details={"supplier_id": str(supplier.pk)})
    return True