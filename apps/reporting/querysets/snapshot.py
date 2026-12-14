# apps/reporting/querysets/snapshot.py
from apps.reporting.querysets.base import SnapshotQuerySet, TenantSnapshotQuerySet


class DailyStockSnapshotQuerySet(SnapshotQuerySet):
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

    def latest_for_scope(self):
        return self.ordered_for_read().order_by("-snapshot_date", "warehouse_id", "product_id")


class DailyMovementAggregateQuerySet(SnapshotQuerySet):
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

    def nonzero(self):
        return self.exclude(stock_in=0, stock_out=0)


class DailySalesAggregateQuerySet(SnapshotQuerySet):
    def for_customer(self, customer):
        if customer is None:
            return self.none()
        return self.filter(customer=customer)

    def for_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)


class DailyProcurementAggregateQuerySet(SnapshotQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)


class DailySupplierAggregateQuerySet(SnapshotQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)


class DailyWarehouseAggregateQuerySet(SnapshotQuerySet):
    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)


class DailyStockSnapshotTenantQuerySet(TenantSnapshotQuerySet, DailyStockSnapshotQuerySet):
    pass


class DailyMovementAggregateTenantQuerySet(TenantSnapshotQuerySet, DailyMovementAggregateQuerySet):
    pass


class DailySalesAggregateTenantQuerySet(TenantSnapshotQuerySet, DailySalesAggregateQuerySet):
    pass


class DailyProcurementAggregateTenantQuerySet(TenantSnapshotQuerySet, DailyProcurementAggregateQuerySet):
    pass


class DailySupplierAggregateTenantQuerySet(TenantSnapshotQuerySet, DailySupplierAggregateQuerySet):
    pass


class DailyWarehouseAggregateTenantQuerySet(TenantSnapshotQuerySet, DailyWarehouseAggregateQuerySet):
    pass