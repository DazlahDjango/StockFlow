from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.inventory.models import StockAdjustment, StockCount, StockTransfer

__all__ = ["on_transfer_status_change", "on_adjustment_status_change", "on_count_status_change"]


@receiver(pre_save, sender=StockTransfer)
def on_transfer_status_change(sender, instance, **kwargs):
    if instance.pk is None:
        return
    previous = sender.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
    if previous is not None and previous != instance.status:
        instance._previous_status = previous


@receiver(pre_save, sender=StockAdjustment)
def on_adjustment_status_change(sender, instance, **kwargs):
    if instance.pk is None:
        return
    previous = sender.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
    if previous is not None and previous != instance.status:
        instance._previous_status = previous


@receiver(pre_save, sender=StockCount)
def on_count_status_change(sender, instance, **kwargs):
    if instance.pk is None:
        return
    previous = sender.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
    if previous is not None and previous != instance.status:
        instance._previous_status = previous