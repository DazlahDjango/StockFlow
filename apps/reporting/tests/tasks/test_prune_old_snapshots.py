# apps/reporting/tests/tasks/test_prune_old_snapshots.py
from datetime import timedelta

from django.utils import timezone

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.tasks.maintenance.prune_old_snapshots import prune_old_snapshots

__all__ = []


def test_prune_old_snapshots_deletes_old_rows(db, tenant):
    old_date = timezone.localdate() - timedelta(days=400)
    from apps.reporting.tests.factories import DailyStockSnapshotFactory
    old = DailyStockSnapshotFactory(tenant=tenant, snapshot_date=old_date)
    result = prune_old_snapshots.apply(args=(365,))
    assert result.result["cutoff"]
    assert not DailyStockSnapshot.objects.filter(pk=old.pk).exists()


def test_prune_old_snapshots_keeps_recent(db, tenant):
    from datetime import date
    from apps.reporting.tests.factories import DailyStockSnapshotFactory
    recent = DailyStockSnapshotFactory(tenant=tenant, snapshot_date=timezone.localdate())
    prune_old_snapshots.apply(args=(365,))
    assert DailyStockSnapshot.objects.filter(pk=recent.pk).exists()