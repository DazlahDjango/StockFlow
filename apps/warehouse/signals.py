from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.warehouse.constants import AssignmentStatus, WarehouseStatus
from apps.warehouse.models import UserWarehouseAssignment, Warehouse


@receiver(pre_save, sender=Warehouse)
def warehouse_prevent_archived_default(sender, instance, **kwargs):
    if instance.is_default and instance.status == WarehouseStatus.ARCHIVED:
        instance.is_default = False


@receiver(pre_save, sender=UserWarehouseAssignment)
def assignment_prevent_primary_on_non_active(sender, instance, **kwargs):
    if instance.is_primary and instance.status != AssignmentStatus.ACTIVE:
        instance.is_primary = False


@receiver(post_save, sender=Warehouse)
def warehouse_invalidate_settings_cache(sender, instance, created, **kwargs):
    from django.core.cache import cache
    cache.delete(f"warehouse:effective:{instance.tenant_id}:{instance.pk}")


@receiver(post_save, sender=UserWarehouseAssignment)
def assignment_invalidate_scope_cache(sender, instance, created, **kwargs):
    from django.core.cache import cache
    cache.delete(f"warehouse:scope:{instance.tenant_id}:{instance.user_id}")