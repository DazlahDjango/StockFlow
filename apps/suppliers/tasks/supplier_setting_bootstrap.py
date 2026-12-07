# apps/suppliers/tasks/supplier_setting_bootstrap.py

from celery import shared_task

from apps.suppliers.services.context import get_context
from apps.suppliers.services.quota import ensure_default_quotas
from apps.suppliers.services.setting import ensure_default_settings

__all__ = ["bootstrap_tenant_supplier_settings"]


@shared_task(bind=True, name="suppliers.tasks.supplier_setting_bootstrap.bootstrap_tenant_supplier_settings")
def bootstrap_tenant_supplier_settings(self, *, tenant_id, actor_id):
    from apps.accounts.models import User
    from apps.tenants.models import Tenant
    tenant = Tenant.objects.filter(pk=tenant_id).first()
    user = User.objects.filter(pk=actor_id).first()
    if tenant is None or user is None:
        return {"status": "invalid_context"}
    from apps.accounts.access.actor import Actor
    actor = Actor(
        user_id=str(user.pk),
        tenant_id=str(tenant.pk),
        membership_id="",
        email=getattr(user, "email", ""),
        user_type=getattr(user, "user_type", ""),
        is_tenant_owner=True,
        is_tenant_admin=True,
    )
    context = get_context(actor=actor, tenant=tenant)
    settings_created = ensure_default_settings(context=context)
    quotas_created = ensure_default_quotas(context=context)
    return {"status": "ok", "settings": len(settings_created), "quotas": len(quotas_created)}