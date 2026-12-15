# apps/reporting/tests/isolation/test_export_isolation.py
import pytest

from apps.reporting.models import ReportExportJob
from apps.reporting.services.export import export_job_service
from apps.reporting.tests.factories import ReportExportJobFactory

__all__ = []


def test_export_job_lookup_scoped_by_scope(scope, other_scope, tenant, other_tenant, owner_user, other_user):
    other_job = ReportExportJobFactory(tenant=other_tenant, requested_by=other_user)
    assert ReportExportJob.objects.for_scope(scope).filter(pk=other_job.pk).exists() is False
    assert ReportExportJob.objects.for_scope(other_scope).filter(pk=other_job.pk).exists() is True


def test_export_get_unknown_id_raises_not_found(scope):
    from apps.reporting.exceptions import ReportingExportJobNotFound
    with pytest.raises(ReportingExportJobNotFound):
        export_job_service.get(scope, 999999)


def test_export_list_never_returns_other_tenant(scope, tenant, other_tenant, owner_user, other_user):
    ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    ReportExportJobFactory(tenant=other_tenant, requested_by=other_user)
    jobs = list(export_job_service.list_jobs(scope))
    assert all(j.tenant_id == tenant.pk for j in jobs)
    assert all(j.tenant_id != other_tenant.pk for j in jobs)


def test_export_cancel_other_tenant_job_404(scope, other_tenant, other_user):
    from apps.reporting.exceptions import ReportingExportJobNotFound
    other_job = ReportExportJobFactory(tenant=other_tenant, requested_by=other_user, status="pending")
    with pytest.raises(ReportingExportJobNotFound):
        export_job_service.cancel(scope, other_job.pk, actor=scope.actor)


def test_export_task_rejects_tenant_mismatch(scope, tenant, other_tenant):
    """The generate_report_export task re-checks that the job's tenant matches the tenant_id it received."""
    from apps.reporting.tasks.exports.generate_report_export import generate_report_export
    job = ReportExportJobFactory(tenant=tenant, status="pending")
    result = generate_report_export.apply(args=(job.pk, str(other_tenant.pk)))
    assert result.result["status"] == "tenant_mismatch"