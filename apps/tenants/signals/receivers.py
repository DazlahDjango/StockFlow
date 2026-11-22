from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant


@receiver(post_save, sender=Tenant, dispatch_uid="tenants.tenant.status_transition_signal")
def _on_tenant_saved(sender, instance, created, **kwargs):
    from apps.tenants.signals.handlers import handle_tenant_status_change
    if created:
        return
    handle_tenant_status_change(instance)


@receiver(post_save, sender=Tenant, dispatch_uid="tenants.tenant.created_signal")
def _on_tenant_created(sender, instance, created, **kwargs):
    from apps.tenants.signals.handlers import handle_tenant_created
    if not created:
        return
    handle_tenant_created(instance)