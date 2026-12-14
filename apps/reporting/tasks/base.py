# apps/reporting/tasks/base.py
from django.utils import timezone

from apps.reporting.access.report_scope import build_report_scope
from apps.reporting.exceptions import ReportingTenantRequired

__all__ = ["resolve_scope_for_tenant", "current_date_window"]


def resolve_scope_for_tenant(tenant_id, *, start_date=None, end_date=None, warehouse_ids=None, timezone_name=None):
    from apps.tenants.models import Tenant
    if tenant_id is None:
        raise ReportingTenantRequired("A tenant id is required to resolve a task scope.")
    tenant = Tenant.objects.all_tenants().filter(pk=tenant_id).first()
    if tenant is None:
        raise ReportingTenantRequired("Tenant not found for task scope.", details={"tenant_id": str(tenant_id)})
    if not getattr(tenant, "is_active", True):
        raise ReportingTenantRequired("Tenant is not active.", details={"tenant_id": str(tenant.pk)})
    return build_report_scope(
        tenant=tenant,
        warehouse_ids=warehouse_ids,
        start_date=start_date,
        end_date=end_date,
        timezone_name=timezone_name,
    )


def current_date_window(*, days=1):
    end = timezone.localdate()
    start = end if days <= 1 else end - timezone.timedelta(days=days - 1)
    return start, end