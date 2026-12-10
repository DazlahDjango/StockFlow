# apps/suppliers/tests/tasks/test_supplier_setting_bootstrap_task.py

from apps.suppliers.constants import SupplierQuotaKey, SupplierSettingKey
from apps.suppliers.models import SupplierQuota, SupplierSetting
from apps.suppliers.tasks.supplier_setting_bootstrap import bootstrap_tenant_supplier_settings

__all__ = [
    "test_bootstrap_creates_settings_and_quotas",
]


def test_bootstrap_creates_settings_and_quotas(tenant, owner_user):
    bootstrap_tenant_supplier_settings(tenant_id=tenant.pk, actor_id=owner_user.pk)
    assert SupplierSetting.objects.for_tenant(tenant).count() == len(SupplierSettingKey.values)
    assert SupplierQuota.objects.for_tenant(tenant).count() == len(SupplierQuotaKey.values)