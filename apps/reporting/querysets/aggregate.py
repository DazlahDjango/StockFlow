# apps/reporting/querysets/aggregate.py
from apps.reporting.querysets.base import AggregateQuerySet, TenantAggregateQuerySet


class StockAggregateQuerySet(AggregateQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def for_products(self, product_ids):
        if not product_ids:
            return self.none()
        return self.filter(product_id__in=list(product_ids))

    def for_category(self, category):
        if category is None:
            return self.none()
        return self.filter(category=category)

    def for_categories(self, category_ids):
        if not category_ids:
            return self.none()
        return self.filter(category_id__in=list(category_ids))


class MovementAggregateQuerySet(AggregateQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def for_products(self, product_ids):
        if not product_ids:
            return self.none()
        return self.filter(product_id__in=list(product_ids))

    def for_reason(self, reason):
        if reason is None:
            return self.none()
        return self.filter(reason=reason)


class SalesAggregateQuerySet(AggregateQuerySet):
    def for_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def for_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)


class ProcurementAggregateQuerySet(AggregateQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)


class SupplierAggregateQuerySet(AggregateQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)


class WarehouseAggregateQuerySet(AggregateQuerySet):
    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)


class StockAggregateTenantQuerySet(TenantAggregateQuerySet, StockAggregateQuerySet):
    pass


class MovementAggregateTenantQuerySet(TenantAggregateQuerySet, MovementAggregateQuerySet):
    pass


class SalesAggregateTenantQuerySet(TenantAggregateQuerySet, SalesAggregateQuerySet):
    pass


class ProcurementAggregateTenantQuerySet(TenantAggregateQuerySet, ProcurementAggregateQuerySet):
    pass


class SupplierAggregateTenantQuerySet(TenantAggregateQuerySet, SupplierAggregateQuerySet):
    pass


class WarehouseAggregateTenantQuerySet(TenantAggregateQuerySet, WarehouseAggregateQuerySet):
    pass