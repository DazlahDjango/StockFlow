# apps/suppliers/tasks/supplier_quota_recount.py

from celery import shared_task

from apps.suppliers.constants import SupplierQuotaKey
from apps.suppliers.models import Supplier, SupplierAddress, SupplierBankAccount, SupplierContact, SupplierDocument, SupplierNote, SupplierQuota, SupplierCategory

__all__ = ["recount_tenant_quotas"]


@shared_task(bind=True, name="suppliers.tasks.supplier_quota_recount.recount_tenant_quotas")
def recount_tenant_quotas(self, *, tenant_id=None):
    tenants = SupplierQuota.objects.values_list("tenant_id", flat=True).distinct()
    if tenant_id:
        tenants = [tenant_id]
    results = []
    for tenant_pk in tenants:
        from apps.tenants.models import Tenant
        tenant = Tenant.objects.filter(pk=tenant_pk).first()
        if tenant is None:
            continue
        used = {
            SupplierQuotaKey.MAX_SUPPLIERS: Supplier.objects.for_tenant(tenant).active().count(),
            SupplierQuotaKey.MAX_CATEGORIES: SupplierCategory.objects.for_tenant(tenant).active().count(),
        }
        for key, count in used.items():
            quota = SupplierQuota.objects.for_tenant(tenant).for_key(key).first()
            if quota is None:
                continue
            if quota.used != count:
                quota.used = count
                quota.save(update_fields=["used", "updated_at"])
                results.append({"tenant_id": str(tenant.pk), "key": key, "used": count})
    return {"status": "ok", "updated": results}