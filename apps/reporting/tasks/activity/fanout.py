# apps/reporting/tasks/activity/fanout.py
from celery import shared_task
from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant

__all__ = ["fanout_build_activity_feed"]


@shared_task(name="reporting.tasks.activity.fanout_build_activity_feed")
def fanout_build_activity_feed(days=30, limit=500):
    from apps.reporting.tasks.activity.build_activity_feed import build_activity_feed
    ids = list(
        Tenant.objects.all_tenants()
        .filter(is_deleted=False, status=TenantStatus.ACTIVE)
        .values_list("id", flat=True)
    )
    for tid in ids:
        build_activity_feed.delay(str(tid), days=days, limit=limit)
    return {"enqueued": len(ids)}