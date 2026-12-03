# apps/catalog/signals.py

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.catalog.models import Product, ProductVariant

__all__ = ["pre_save_product_capture", "post_save_product_slug_backfill", "pre_save_variant_capture"]


@receiver(pre_save, sender=Product)
def pre_save_product_capture(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._catalog_pre_save_slug = Product.all_objects.get(pk=instance.pk).slug
        except Product.DoesNotExist:
            instance._catalog_pre_save_slug = None
    else:
        instance._catalog_pre_save_slug = None


@receiver(post_save, sender=Product)
def post_save_product_slug_backfill(sender, instance, created, **kwargs):
    if not created:
        return
    if not instance.slug and instance.name:
        from django.utils.text import slugify
        from apps.catalog.constants import CATALOG_SLUG_MAX_LENGTH
        slug = slugify(instance.name)[:CATALOG_SLUG_MAX_LENGTH]
        if slug and slug != instance.slug:
            Product.all_objects.filter(pk=instance.pk, slug="").update(slug=slug)


@receiver(pre_save, sender=ProductVariant)
def pre_save_variant_capture(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._catalog_pre_save_sku = ProductVariant.all_objects.get(pk=instance.pk).sku
        except ProductVariant.DoesNotExist:
            instance._catalog_pre_save_sku = None
    else:
        instance._catalog_pre_save_sku = None