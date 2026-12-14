# apps/reporting/managers/snapshot.py
from django.db import models

from apps.reporting.querysets.snapshot import (
    DailyMovementAggregateQuerySet,
    DailyMovementAggregateTenantQuerySet,
    DailyProcurementAggregateQuerySet,
    DailyProcurementAggregateTenantQuerySet,
    DailySalesAggregateQuerySet,
    DailySalesAggregateTenantQuerySet,
    DailyStockSnapshotQuerySet,
    DailyStockSnapshotTenantQuerySet,
    DailySupplierAggregateQuerySet,
    DailySupplierAggregateTenantQuerySet,
    DailyWarehouseAggregateQuerySet,
    DailyWarehouseAggregateTenantQuerySet,
)


class DailyStockSnapshotManager(models.Manager.from_queryset(DailyStockSnapshotQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def latest_for_scope(self, scope):
        return self.get_queryset().for_scope(scope).latest_for_scope()


class DailyStockSnapshotTenantManager(models.Manager.from_queryset(DailyStockSnapshotTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def latest_for_scope(self, scope):
        return self.get_queryset().for_scope(scope).latest_for_scope()


class DailyMovementAggregateManager(models.Manager.from_queryset(DailyMovementAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailyMovementAggregateTenantManager(models.Manager.from_queryset(DailyMovementAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailySalesAggregateManager(models.Manager.from_queryset(DailySalesAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailySalesAggregateTenantManager(models.Manager.from_queryset(DailySalesAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailyProcurementAggregateManager(models.Manager.from_queryset(DailyProcurementAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailyProcurementAggregateTenantManager(models.Manager.from_queryset(DailyProcurementAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailySupplierAggregateManager(models.Manager.from_queryset(DailySupplierAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailySupplierAggregateTenantManager(models.Manager.from_queryset(DailySupplierAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailyWarehouseAggregateManager(models.Manager.from_queryset(DailyWarehouseAggregateQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class DailyWarehouseAggregateTenantManager(models.Manager.from_queryset(DailyWarehouseAggregateTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)