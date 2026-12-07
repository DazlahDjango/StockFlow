# apps/suppliers/services/setting/validate.py

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.exceptions import SupplierSettingNotFoundError, SupplierValidationError

__all__ = ["validate_setting_key", "validate_setting_value"]


def validate_setting_key(key):
    if not key:
        raise SupplierValidationError(details={"reason": "key_required"})
    if key not in SupplierSettingKey.values:
        raise SupplierSettingNotFoundError(details={"reason": "unknown_key", "key": key})
    return key


def validate_setting_value(*, key, value):
    validate_setting_key(key)
    default = SUPPLIER_DEFAULT_SETTINGS.get(key)
    if default is None:
        return value
    expected_type = type(default)
    if isinstance(default, bool):
        if not isinstance(value, bool):
            raise SupplierValidationError(details={"reason": "invalid_type", "key": key, "expected": "bool"})
        return value
    if isinstance(default, int) and not isinstance(default, bool):
        if not isinstance(value, int) or isinstance(value, bool):
            raise SupplierValidationError(details={"reason": "invalid_type", "key": key, "expected": "int"})
        if value < 0:
            raise SupplierValidationError(details={"reason": "negative_value", "key": key})
        return value
    if isinstance(default, (list, tuple)):
        if not isinstance(value, (list, tuple)):
            raise SupplierValidationError(details={"reason": "invalid_type", "key": key, "expected": "list"})
        return list(value)
    if isinstance(default, str):
        if not isinstance(value, str):
            raise SupplierValidationError(details={"reason": "invalid_type", "key": key, "expected": "str"})
        return value
    return value