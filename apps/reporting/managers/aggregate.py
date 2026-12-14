# apps/reporting/managers/aggregate.py
from django.db import models

from apps.reporting.querysets.aggregate import (
    MovementAggregateQuerySet,
    MovementAggregateTenantQuerySet,
    ProcurementAggregateQuerySet,
    ProcurementAggregateTenantQuerySet,
    SalesAggregateQuerySet,
    SalesAggregateTenantQuerySet,
    StockAggregateQuerySet,
    StockAggregateTenantQuerySet,
    SupplierAggregateQuerySet,
    SupplierAggregateTenantQuerySet,
    WarehouseAggregateQuerySet,
    WarehouseAggregateTenantQuerySet,
)


class StockAggregateManager(models.Manager.from_queryset(StockAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class StockAggregateTenantManager(models.Manager.from_queryset(StockAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class MovementAggregateManager(models.Manager.from_queryset(MovementAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class MovementAggregateTenantManager(models.Manager.from_queryset(MovementAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class SalesAggregateManager(models.Manager.from_queryset(SalesAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class SalesAggregateTenantManager(models.Manager.from_queryset(SalesAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class ProcurementAggregateManager(models.Manager.from_queryset(ProcurementAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class ProcurementAggregateTenantManager(models.Manager.from_queryset(ProcurementAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class SupplierAggregateManager(models.Manager.from_queryset(SupplierAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class SupplierAggregateTenantManager(models.Manager.from_queryset(SupplierAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class WarehouseAggregateManager(models.Manager.from_queryset(WarehouseAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class WarehouseAggregateTenantManager(models.Manager.from_queryset(WarehouseAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)