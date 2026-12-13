import logging
from functools import wraps

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection

logger = logging.getLogger("apps.accounts.tasks")


def tenant_task(name, *, autoretry_for=(Exception,), max_retries=3, default_retry_delay=10, acks_late=True, **options):
    def decorator(func):
        return shared_task(
            bind=True,
            name=name,
            autoretry_for=autoretry_for,
            max_retries=max_retries,
            default_retry_delay=default_retry_delay,
            acks_late=acks_late,
            **options,
        )(func)
    return decorator


def requires_tenant(func):
    @wraps(func)
    def wrapper(self, *args, tenant_id=None, **kwargs):
        if not tenant_id:
            logger.warning("tasks.tenant_missing", extra={"task": getattr(self, "name", "unknown"), "args": args})
            return {"skipped": True, "reason": "tenant_id_missing"}
        from apps.tenants.models.tenant import Tenant
        tenant = Tenant.objects.filter(pk=tenant_id).first()
        if tenant is None:
            logger.warning("tasks.tenant_not_found", extra={"task": getattr(self, "name", "unknown"), "tenant_id": str(tenant_id)})
            return {"skipped": True, "reason": "tenant_not_found"}
        return func(self, *args, tenant=tenant, **kwargs)
    return wrapper


def send_email(*, to, subject, text_body="", html_body="", from_email=None, reply_to=None, headers=None, tags=None):
    recipients = [to] if isinstance(to, str) else list(to or [])
    recipients = [r.strip().lower() for r in recipients if r and r.strip()]
    if not recipients:
        return {"sent": False, "reason": "no_recipients"}
    sender = from_email or getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@stockflow.local")
    message = EmailMultiAlternatives(subject=subject, body=text_body or "", from_email=sender, to=recipients, reply_to=reply_to or None, headers=headers or {})
    if html_body:
        message.attach_alternative(html_body, "text/html")
    if tags:
        message.tags = list(tags)
    connection = get_connection()
    sent = message.send(fail_silently=False)
    return {"sent": bool(sent), "recipients": recipients, "sender": sender, "connection": connection.__class__.__name__}