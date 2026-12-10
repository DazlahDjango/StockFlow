# apps/suppliers/tests/tasks/test_supplier_quota_recount_task.py

from apps.suppliers.constants import SupplierQuotaKey
from apps.suppliers.models import SupplierQuota
from apps.suppliers.services.context import get_context
from apps.suppliers.services.quota import set_quota_usage
from apps.suppliers.services.supplier import create_supplier
from apps.suppliers.tasks.supplier_quota_recount import recount_tenant_quotas

__all__ = [
    "test_recount_tenant_quotas_updates_supplier_count",
]


def test_recount_tenant_quotas_updates_supplier_count(actor, tenant):
    from apps.suppliers.tests.factories import SupplierQuotaFactory

    SupplierQuotaFactory(tenant=tenant, key=SupplierQuotaKey.MAX_SUPPLIERS, used=999, limit=100000)
    context = get_context(actor=actor, tenant=tenant)
    create_supplier(context=context, payload={"name": "Recount A", "code": "RC-A", "slug": "rc-a"})
    create_supplier(context=context, payload={"name": "Recount B", "code": "RC-B", "slug": "rc-b"})

    recount_tenant_quotas(tenant_id=tenant.pk)

    quota = SupplierQuota.objects.for_tenant(tenant).filter(key=SupplierQuotaKey.MAX_SUPPLIERS).first()
    assert quota.used == 2