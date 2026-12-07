# apps/sales/tasks/notifications.py

from celery import shared_task

__all__ = [
    "send_order_notification",
    "send_return_notification",
    "send_dispatch_notification",
]


@shared_task(bind=True, name="apps.sales.tasks.notifications.send_order_notification", max_retries=3, default_retry_delay=60)
def send_order_notification(self, tenant_id, order_id, event_code, recipients=None):
    if not tenant_id or not order_id:
        raise ValueError("tenant_id and order_id are required.")
    return {
        "tenant_id": str(tenant_id),
        "order_id": str(order_id),
        "event_code": event_code,
        "recipients": list(recipients or []),
        "status": "queued",
    }


@shared_task(bind=True, name="apps.sales.tasks.notifications.send_return_notification", max_retries=3, default_retry_delay=60)
def send_return_notification(self, tenant_id, return_id, event_code, recipients=None):
    if not tenant_id or not return_id:
        raise ValueError("tenant_id and return_id are required.")
    return {
        "tenant_id": str(tenant_id),
        "return_id": str(return_id),
        "event_code": event_code,
        "recipients": list(recipients or []),
        "status": "queued",
    }


@shared_task(bind=True, name="apps.sales.tasks.notifications.send_dispatch_notification", max_retries=3, default_retry_delay=60)
def send_dispatch_notification(self, tenant_id, dispatch_id, event_code, recipients=None):
    if not tenant_id or not dispatch_id:
        raise ValueError("tenant_id and dispatch_id are required.")
    return {
        "tenant_id": str(tenant_id),
        "dispatch_id": str(dispatch_id),
        "event_code": event_code,
        "recipients": list(recipients or []),
        "status": "queued",
    }