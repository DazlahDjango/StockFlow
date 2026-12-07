from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.procurement.models import GoodsReceipt, GoodsReceiptLine, PurchaseOrder, PurchaseOrderLine, PurchaseRequest, PurchaseRequestLine


@receiver(post_save, sender=PurchaseRequestLine)
def purchase_request_line_recalculate_total(sender, instance, **kwargs):
    if instance.is_deleted:
        return
    from decimal import Decimal
    quantity = Decimal(instance.quantity or 0)
    estimated_unit_price = Decimal(instance.estimated_unit_price or 0)
    line_total = (quantity * estimated_unit_price).quantize(Decimal("0.0001"))
    if line_total != instance.line_total:
        PurchaseRequestLine.objects.filter(pk=instance.pk).update(line_total=line_total)


@receiver(post_save, sender=PurchaseOrderLine)
def purchase_order_line_recalculate_total(sender, instance, **kwargs):
    if instance.is_deleted:
        return
    from decimal import Decimal
    quantity = Decimal(instance.quantity or 0)
    unit_price = Decimal(instance.unit_price or 0)
    discount_percent = Decimal(instance.discount_percent or 0)
    tax_percent = Decimal(instance.tax_percent or 0)
    gross = quantity * unit_price
    discount = gross * (discount_percent / Decimal("100"))
    net = gross - discount
    tax = net * (tax_percent / Decimal("100"))
    line_total = (net + tax).quantize(Decimal("0.0001"))
    if line_total != instance.line_total:
        PurchaseOrderLine.objects.filter(pk=instance.pk).update(line_total=line_total)


@receiver(post_save, sender=PurchaseOrder)
def purchase_order_status_snapshot(sender, instance, created, **kwargs):
    if created:
        return


@receiver(post_save, sender=GoodsReceipt)
def goods_receipt_status_snapshot(sender, instance, created, **kwargs):
    if created:
        return


@receiver(post_save, sender=GoodsReceiptLine)
def goods_receipt_line_snapshot(sender, instance, created, **kwargs):
    if created:
        return