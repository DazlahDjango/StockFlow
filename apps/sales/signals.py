# apps/sales/signals.py

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.sales.constants import CustomerStatus
from apps.sales.models import Customer, Dispatch, ReturnOrder, SalesOrder


@receiver(pre_save, sender=Customer)
def customer_pre_save(sender, instance, **kwargs):
    if instance.pk:
        previous = sender.all_objects.filter(pk=instance.pk).only("status", "credit_used").first()
        if previous is not None:
            if previous.status != CustomerStatus.BLACKLISTED and instance.status == CustomerStatus.BLACKLISTED and not instance.blacklisted_at:
                from django.utils import timezone
                instance.blacklisted_at = timezone.now()
    if instance.credit_used is None:
        instance.credit_used = 0
    if instance.credit_limit is None:
        instance.credit_limit = 0


@receiver(post_save, sender=SalesOrder)
def sales_order_post_save(sender, instance, created, **kwargs):
    if created and instance.idempotency_key:
        pass


@receiver(post_save, sender=Dispatch)
def dispatch_post_save(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.fulfilment_id is not None and instance.fulfilment.dispatch_id is None:
        Dispatch.objects.filter(pk=instance.pk).update(fulfilment_id=instance.fulfilment_id)


@receiver(post_save, sender=ReturnOrder)
def return_order_post_save(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.quantity_returned is None:
        ReturnOrder.objects.filter(pk=instance.pk).update(quantity_returned=0)