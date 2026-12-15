# apps/reporting/tests/test_smoke.py
import pytest

from apps.reporting.access.report_registry import ReportRegistry
from apps.reporting.models import (
    ActivityFeedEntry,
    AuditActivityEntry,
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
    MovementAggregate,
    ProcurementAggregate,
    ReportExportJob,
    ReportRun,
    SalesAggregate,
    SavedReportDefinition,
    StockAggregate,
    SupplierAggregate,
    WarehouseAggregate,
)


def test_factories_import():
    from apps.reporting.tests.factories import (
        ActivityFeedEntryFactory,
        DailyStockSnapshotFactory,
        ReportExportJobFactory,
        ReportRunFactory,
        SavedReportDefinitionFactory,
        TenantFactory,
        UserFactory,
    )
    assert all(obj is not None for obj in (UserFactory, TenantFactory, DailyStockSnapshotFactory, ActivityFeedEntryFactory, ReportExportJobFactory, SavedReportDefinitionFactory, ReportRunFactory))


def test_report_registry_populated():
    assert ReportRegistry.has("accounts.users.summary")
    assert ReportRegistry.has("accounts.mfa.summary")
    assert ReportRegistry.has("inventory.balances.summary")
    assert ReportRegistry.has("sales.orders.summary")
    assert ReportRegistry.has("procurement.orders.summary")
    assert ReportRegistry.has("suppliers.suppliers.summary")
    assert ReportRegistry.has("warehouse.warehouses.summary")
    assert ReportRegistry.has("catalog.products.summary")
    assert ReportRegistry.has("tenants.tenant.summary")
    assert ReportRegistry.has("reporting.snapshots.stock.list")


def test_report_registry_has_no_duplicates():
    from apps.reporting.access.report_registry import ReportRegistry
    keys = [d.key for d in ReportRegistry.list()]
    assert len(keys) == len(set(keys))


def test_reporting_permission_registry_populated():
    from apps.reporting.access.policies import REPORTING_POLICIES
    codes = {p.code for p in REPORTING_POLICIES}
    assert "reporting.dashboard.view" in codes
    assert "reporting.export.create" in codes
    assert "reporting.saved_report.view" in codes
    assert "reporting.admin.configure" in codes


def test_reporting_resource_registry_populated():
    from apps.reporting.access.registry import REPORTING_RESOURCES, ReportingResourceType
    assert any(d.resource_type == ReportingResourceType.SNAPSHOT for d in REPORTING_RESOURCES)
    assert any(d.resource_type == ReportingResourceType.EXPORT_JOB for d in REPORTING_RESOURCES)
    assert any(d.resource_type == ReportingResourceType.REPORT_RUN for d in REPORTING_RESOURCES)


def test_tenant_scoped_models_exist():
    for model in (
        DailyStockSnapshot, DailyMovementAggregate, DailySalesAggregate,
        DailyProcurementAggregate, DailySupplierAggregate, DailyWarehouseAggregate,
        StockAggregate, MovementAggregate, SalesAggregate, ProcurementAggregate,
        SupplierAggregate, WarehouseAggregate, ActivityFeedEntry, AuditActivityEntry,
        ReportExportJob, SavedReportDefinition, ReportRun,
    ):
        assert model._meta.abstract is False
        field_names = {f.name for f in model._meta.get_fields()}
        assert "tenant" in field_names


def test_scope_fixture(scope):
    assert scope.tenant is not None
    assert scope.start_date is not None
    assert scope.end_date is not None
    assert scope.timezone_name
    assert scope.start_date <= scope.end_date


def test_actor_fixture(actor, tenant, owner_user):
    assert actor.user_id == str(owner_user.pk)
    assert actor.tenant_id == str(tenant.pk)
    assert actor.is_authenticated
    assert "reporting.dashboard.view" in actor.permission_codes


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk
    assert DailyStockSnapshot.objects.for_tenant(tenant_a).count() == 0
    assert DailyStockSnapshot.objects.for_tenant(tenant_b).count() == 0
    assert ActivityFeedEntry.objects.for_tenant(tenant_a).count() == 0
    assert ActivityFeedEntry.objects.for_tenant(tenant_b).count() == 0
    assert ReportExportJob.objects.for_tenant(tenant_a).count() == 0
    assert SavedReportDefinition.objects.for_tenant(tenant_a).count() == 0