# apps/reporting/tests/tasks/test_cleanup_expired_exports.py
from datetime import timedelta

from django.utils import timezone

from apps.reporting.models import ReportExportJob
from apps.reporting.tests.factories import ReportExportJobFactory
from apps.reporting.tasks.exports.cleanup_expired_exports import cleanup_expired_exports

__all__ = []


def test_cleanup_expired_exports_soft_deletes_old_jobs(db, tenant):
    old_job = ReportExportJobFactory(
        tenant=tenant, status="completed",
        expires_at=timezone.now() - timedelta(days=10),
    )
    result = cleanup_expired_exports.apply()
    assert result.result["pruned"] >= 1
    old_job.refresh_from_db()
    assert old_job.is_deleted is True


def test_cleanup_expired_exports_leaves_fresh_jobs(db, tenant):
    fresh = ReportExportJobFactory(
        tenant=tenant, status="completed",
        expires_at=timezone.now() + timedelta(days=5),
    )
    cleanup_expired_exports.apply()
    fresh.refresh_from_db()
    assert fresh.is_deleted is False