# apps/suppliers/services/quota/validate.py

from apps.suppliers.constants import SUPPLIER_DEFAULT_QUOTAS, SupplierQuotaKey
from apps.suppliers.exceptions import SupplierQuotaExceededError, SupplierQuotaNotFoundError, SupplierValidationError

__all__ = ["validate_quota_key", "validate_quota_limit", "validate_quota_usage"]


def validate_quota_key(key):
    if not key:
        raise SupplierValidationError(details={"reason": "key_required"})
    if key not in SupplierQuotaKey.values:
        raise SupplierQuotaNotFoundError(details={"reason": "unknown_key", "key": key})
    return key


def validate_quota_limit(*, key, limit):
    validate_quota_key(key)
    if limit is None:
        return SUPPLIER_DEFAULT_QUOTAS.get(key)
    try:
        value = int(limit)
    except (TypeError, ValueError):
        raise SupplierValidationError(details={"reason": "invalid_limit", "key": key, "limit": str(limit)})
    if value < 0:
        raise SupplierValidationError(details={"reason": "negative_limit", "key": key})
    return value


def validate_quota_usage(*, key, used):
    validate_quota_key(key)
    try:
        value = int(used)
    except (TypeError, ValueError):
        raise SupplierValidationError(details={"reason": "invalid_usage", "key": key, "used": str(used)})
    if value < 0:
        raise SupplierValidationError(details={"reason": "negative_usage", "key": key})
    return value