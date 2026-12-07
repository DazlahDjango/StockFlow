# apps/suppliers/tasks/supplier_export.py

from celery import shared_task

from apps.suppliers.services.context import get_context
from apps.suppliers.services.import_export import export_suppliers_csv, export_suppliers_json

__all__ = ["export_suppliers_task"]


@shared_task(bind=True, name="suppliers.tasks.supplier_export.export_suppliers_task")
def export_suppliers_task(self, *, tenant_id, actor_id, format="csv", filters=None, fields=None, request_meta=None):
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
    filter_set = None
    if filters:
        from apps.suppliers.services.filters import SupplierFilterSet
        filter_set = SupplierFilterSet(**filters)
    if format == "csv":
        result = export_suppliers_csv(context=context, filter_set=filter_set, fields=fields)
    else:
        result = export_suppliers_json(context=context, filter_set=filter_set, fields=fields)
    return {"status": "ok", **result}