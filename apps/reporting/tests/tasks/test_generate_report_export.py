# apps/reporting/tests/tasks/test_generate_report_export.py
from datetime import date

import pytest
from django.core.files.base import ContentFile

from apps.reporting.models import ReportExportJob
from apps.reporting.tests.factories import ReportExportJobFactory
from apps.reporting.tasks.exports.generate_report_export import generate_report_export

__all__ = []


def test_generate_report_export_success(tenant_for_task, override_provider, owner_user=None):
    from apps.accounts.models import User
    from apps.tenants.models import TenantMembership
    owner = User.objects.create_user(email="exp-owner@test.local", username="exp_owner", password="pw-123")
    TenantMembership.objects.create(tenant=tenant_for_task, user=owner, role="tenant_admin", status="active", is_active=True)
    job = ReportExportJobFactory(
        tenant=tenant_for_task, requested_by=owner, status="pending",
        report_key="accounts.users.summary", format="csv", parameters={"days": 30},
        scope_payload={"tenant_id": str(tenant_for_task.pk), "timezone": "UTC", "warehouse_ids": None, "start_date": None, "end_date": None, "filters": {}},
    )
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 5, "active": 3})
    result = generate_report_export.apply(args=(job.pk, str(tenant_for_task.pk)))
    payload = result.result
    assert payload["status"] == "completed"
    assert payload["row_count"] == 1
    job.refresh_from_db()
    assert job.status == "completed"
    assert job.file_name
    assert job.completed_at is not None


def test_generate_report_export_missing_job(db):
    result = generate_report_export.apply(args=(999999, "1"))
    assert result.result["status"] == "missing"


def test_generate_report_export_tenant_mismatch(tenant_for_task, other_tenant=None, db=None):
    from apps.tenants.services import create_tenant
    from apps.accounts.models import User
    owner = User.objects.create_user(email="mm-owner@test.local", username="mm_owner", password="pw-123")
    other = create_tenant(actor=owner, slug="mm-tenant", name="MM Tenant")
    job = ReportExportJobFactory(
        tenant=tenant_for_task, status="pending",
        report_key="accounts.users.summary", format="csv",
    )
    result = generate_report_export.apply(args=(job.pk, str(other.pk)))
    assert result.result["status"] == "tenant_mismatch"


def test_generate_report_export_fails_on_provider_error(tenant_for_task, override_provider):
    from apps.accounts.models import User
    from apps.tenants.models import TenantMembership
    owner = User.objects.create_user(email="fail-owner@test.local", username="fail_owner", password="pw-123")
    TenantMembership.objects.create(tenant=tenant_for_task, user=owner, role="tenant_admin", status="active", is_active=True)
    job = ReportExportJobFactory(
        tenant=tenant_for_task, requested_by=owner, status="pending",
        report_key="accounts.users.summary", format="csv",
        scope_payload={"tenant_id": str(tenant_for_task.pk), "timezone": "UTC"},
    )

    def boom(scope, **kw):
        raise RuntimeError("provider failure")

    override_provider("accounts", "get_users_summary", boom)
    result = generate_report_export.apply(args=(job.pk, str(tenant_for_task.pk)))
    assert result.result["status"] == "failed"
    job.refresh_from_db()
    assert job.status == "failed"


def test_generate_report_export_skips_non_pending(tenant_for_task):
    job = ReportExportJobFactory(tenant=tenant_for_task, status="completed")
    result = generate_report_export.apply(args=(job.pk, str(tenant_for_task.pk)))
    assert "skipped" in result.result["status"]