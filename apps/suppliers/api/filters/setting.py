# apps/suppliers/api/filters/setting.py

import django_filters as filters

from apps.suppliers.api.filters.base import SupplierBaseFilter
from apps.suppliers.constants import SupplierSettingKey
from apps.suppliers.models import SupplierSetting

__all__ = ["SupplierSettingFilter"]


class SupplierSettingFilter(SupplierBaseFilter):
    key = filters.MultipleChoiceFilter(choices=SupplierSettingKey.choices)
    is_enabled = filters.BooleanFilter(field_name="is_enabled")

    class Meta:
        model = SupplierSetting
        fields = ("key", "is_enabled")