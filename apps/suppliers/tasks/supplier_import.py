# apps/suppliers/tasks/supplier_import.py

from celery import shared_task

from apps.suppliers.services.import_export import import_suppliers_csv, import_suppliers_json
from apps.suppliers.services.context import get_context

__all__ = ["import_suppliers_task"]


@shared_task(bind=True, name="suppliers.tasks.supplier_import.import_suppliers_task")
def import_suppliers_task(self, *, tenant_id, actor_id, content, format="csv", request_meta=None):
    from apps.accounts.models import User
    from apps.tenants.models import Tenant
    tenant = Tenant.objects.filter(pk=tenant_id).first()
    user = User.objects.filter(pk=actor_id).first()
    if tenant is None or user is None:
        return {"status": "invalid_context", "tenant_id": str(tenant_id), "actor_id": str(actor_id)}
    from apps.accounts.access.actor import Actor
    actor = Actor(
        user_id=str(user.pk),
        tenant_id=str(tenant.pk),
        membership_id="",
        email=getattr(user, "email", ""),
        user_type=getattr(user, "user_type", ""),
        is_tenant_owner=True,
        is_tenant_admin=True,
        ip_address=(request_meta or {}).get("ip_address", ""),
        user_agent=(request_meta or {}).get("user_agent", ""),
    )
    context = get_context(actor=actor, tenant=tenant)
    if format == "csv":
        result = import_suppliers_csv(context=context, content=content)
    else:
        result = import_suppliers_json(context=context, content=content)
    return {"status": "ok", **result}