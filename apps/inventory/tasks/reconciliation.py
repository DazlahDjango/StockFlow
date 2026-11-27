from celery import shared_task

from apps.inventory.models import StockBalance
from apps.inventory.services.reconciliation import ReconciliationService

__all__ = ["reconcile_tenant_balances", "reconcile_all_tenants"]


@shared_task(bind=True, name="inventory.reconcile_tenant_balances", max_retries=3, default_retry_delay=60)
def reconcile_tenant_balances(self, tenant_id):
    from apps.tenants.models import Tenant
    tenant = Tenant.objects.filter(pk=tenant_id).first()
    if tenant is None:
        return {"tenant_id": str(tenant_id), "status": "tenant_missing"}
    report = ReconciliationService.run(tenant=tenant)
    return {"tenant_id": str(tenant.pk), "total_balances": report.total_balances, "violation_count": len(report.violations), "codes": sorted({v.code for v in report.violations})}


@shared_task(name="inventory.reconcile_all_tenants")
def reconcile_all_tenants():
    tenant_ids = list(StockBalance.objects.values_list("tenant_id", flat=True).distinct())
    for tenant_id in tenant_ids:
        reconcile_tenant_balances.delay(str(tenant_id))
    return {"dispatched": len(tenant_ids)}