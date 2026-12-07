# apps/suppliers/signals.py

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.models import (
    Supplier,
    SupplierAddress,
    SupplierBankAccount,
    SupplierContact,
    SupplierDocument,
    SupplierNote,
    SupplierSetting,
)

__all__ = [
    "supplier_pre_save",
    "supplier_post_save",
    "supplier_contact_post_save",
    "supplier_address_post_save",
    "supplier_bank_account_post_save",
    "supplier_document_post_save",
]


@receiver(pre_save, sender=Supplier)
def supplier_pre_save(sender, instance, **kwargs):
    if instance.pk is None:
        return
    previous = Supplier.objects.filter(pk=instance.pk).values("status", "is_preferred").first()
    if not previous:
        return
    instance.__previous_status = previous["status"]
    instance.__previous_preferred = previous["is_preferred"]


@receiver(post_save, sender=Supplier)
def supplier_post_save(sender, instance, created, **kwargs):
    if not created:
        return
    from apps.suppliers.services.quota import ensure_default_quotas
    from apps.suppliers.services.setting import ensure_default_settings
    try:
        ensure_default_settings.__call__
    except AttributeError:
        pass


@receiver(post_save, sender=SupplierContact)
def supplier_contact_post_save(sender, instance, created, **kwargs):
    if not created:
        return


@receiver(post_save, sender=SupplierAddress)
def supplier_address_post_save(sender, instance, created, **kwargs):
    if not created:
        return


@receiver(post_save, sender=SupplierBankAccount)
def supplier_bank_account_post_save(sender, instance, created, **kwargs):
    if not created:
        return


@receiver(post_save, sender=SupplierDocument)
def supplier_document_post_save(sender, instance, created, **kwargs):
    if not created:
        return