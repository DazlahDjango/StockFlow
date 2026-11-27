from django.db import models

from apps.inventory.querysets.base import InventoryQuerySet


class StockBalanceQuerySet(InventoryQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        product_id = getattr(product, "pk", product)
        if product_id is None:
            return self.none()
        return self.filter(product_id=product_id)

    def for_products(self, products):
        ids = [getattr(p, "pk", p) for p in products if p is not None]
        if not ids:
            return self.none()
        return self.filter(product_id__in=ids)

    def with_stock(self):
        return self.filter(quantity_on_hand__gt=0)

    def without_stock(self):
        return self.filter(quantity_on_hand=0)

    def with_available(self):
        return self.filter(quantity_on_hand__gt=models.F("quantity_reserved"))

    def below_quantity(self, threshold):
        if threshold is None:
            return self.none()
        return self.filter(quantity_on_hand__lt=threshold)

    def above_quantity(self, threshold):
        if threshold is None:
            return self.none()
        return self.filter(quantity_on_hand__gt=threshold)

    def with_product(self):
        return self.select_related("product")

    def with_warehouse(self):
        return self.select_related("warehouse")

    def with_product_and_warehouse(self):
        return self.select_related("product", "warehouse")

    def for_update(self):
        return self.select_for_update()

    def for_update_nowait(self):
        return self.select_for_update(nowait=True)

    def for_update_skip_locked(self):
        return self.select_for_update(skip_locked=True)