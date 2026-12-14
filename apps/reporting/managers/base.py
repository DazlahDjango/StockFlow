# apps/reporting/managers/base.py
from django.db import models

from apps.reporting.querysets.base import (
    ReportQuerySet,
    TenantScopedReportQuerySet,
    WarehouseScopedReportQuerySet,
)


class ReportManager(models.Manager.from_queryset(ReportQuerySet)):
    pass


class TenantScopedReportManager(models.Manager.from_queryset(TenantScopedReportQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)


class WarehouseScopedReportManager(models.Manager.from_queryset(WarehouseScopedReportQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def for_warehouse(self, warehouse):
        return self.get_queryset().for_warehouse(warehouse)

    def for_warehouses(self, warehouse_ids):
        return self.get_queryset().for_warehouses(warehouse_ids)