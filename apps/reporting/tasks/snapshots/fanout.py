# apps/reporting/tasks/snapshots/fanout.py
from celery import shared_task

from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant

__all__ = [
    "fanout_rollup_daily_stock",
    "fanout_rollup_daily_movements",
    "fanout_rollup_daily_sales",
    "fanout_rollup_daily_procurement",
    "fanout_rollup_daily_suppliers",
    "fanout_rollup_daily_warehouse",
    "fanout_rollup_reconciliation",
]


def _active_tenant_ids():
    return list(
        Tenant.objects.all_tenants()
        .filter(is_deleted=False, status=TenantStatus.ACTIVE)
        .values_list("id", flat=True)
    )


def _fanout(per_tenant_task):
    ids = _active_tenant_ids()
    for tid in ids:
        per_tenant_task.delay(str(tid))
    return {"enqueued": len(ids)}


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_stock")
def fanout_rollup_daily_stock():
    from apps.reporting.tasks.snapshots.rollup_daily_stock import rollup_daily_stock
    return _fanout(rollup_daily_stock)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_movements")
def fanout_rollup_daily_movements():
    from apps.reporting.tasks.snapshots.rollup_daily_movements import rollup_daily_movements
    return _fanout(rollup_daily_movements)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_sales")
def fanout_rollup_daily_sales():
    from apps.reporting.tasks.snapshots.rollup_daily_sales import rollup_daily_sales
    return _fanout(rollup_daily_sales)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_procurement")
def fanout_rollup_daily_procurement():
    from apps.reporting.tasks.snapshots.rollup_daily_procurement import rollup_daily_procurement
    return _fanout(rollup_daily_procurement)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_suppliers")
def fanout_rollup_daily_suppliers():
    from apps.reporting.tasks.snapshots.rollup_daily_suppliers import rollup_daily_suppliers
    return _fanout(rollup_daily_suppliers)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_daily_warehouse")
def fanout_rollup_daily_warehouse():
    from apps.reporting.tasks.snapshots.rollup_daily_warehouse import rollup_daily_warehouse
    return _fanout(rollup_daily_warehouse)


@shared_task(name="reporting.tasks.snapshots.fanout_rollup_reconciliation")
def fanout_rollup_reconciliation():
    from apps.reporting.tasks.snapshots.rollup_reconciliation import rollup_reconciliation
    return _fanout(rollup_reconciliation)