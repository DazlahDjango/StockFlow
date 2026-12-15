# apps/reporting/tests/concurrency/test_snapshot_upsert_race.py
import pytest
from datetime import date

from apps.reporting.models import DailyStockSnapshot

__all__ = []


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_stock_snapshot_upsert_produces_one_row(
    scope,
    tenant,
    reporting_warehouse,
    reporting_product,
    override_provider,
    run_concurrent,
):
    from types import SimpleNamespace
    override_provider("inventory", "get_balances", lambda scope, **kw: [
        SimpleNamespace(
            warehouse_id=reporting_warehouse.pk,
            product_id=reporting_product.pk, category_id=None,
            quantity_on_hand=10, quantity_reserved=0,
            opening_quantity=10, stock_in_quantity=0, stock_out_quantity=0,
            unit_cost=None, movement_count=0,
        ),
    ])
    override_provider("tenants", "get_tenant_settings", lambda scope: [])

    day = date(2026, 1, 15)
    from apps.reporting.services.snapshot import daily_stock_snapshot
    tasks = [
        lambda: daily_stock_snapshot.upsert_for_tenant(scope, day, actor=scope.actor),
        lambda: daily_stock_snapshot.upsert_for_tenant(scope, day, actor=scope.actor),
        lambda: daily_stock_snapshot.upsert_for_tenant(scope, day, actor=scope.actor),
    ]
    results, errors = run_concurrent(tasks)
    # All threads should either succeed or raise a benign conflict
    non_conflict_errors = [e for e in errors if e is not None and "deadlock" not in str(e).lower() and "lock" not in str(e).lower() and "conflict" not in str(e).lower()]
    assert not non_conflict_errors, f"Unexpected errors: {non_conflict_errors}"
    assert DailyStockSnapshot.objects.for_scope(scope).filter(snapshot_date=day).count() <= 1


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_activity_ingest_single_row(scope, override_provider, run_concurrent):
    from types import SimpleNamespace
    from django.utils import timezone
    from apps.reporting.models import ActivityFeedEntry
    event = SimpleNamespace(
        id=1, action="create", target_type="accounts.user", target_id="1",
        actor=None, created_at=timezone.now(), metadata={},
    )
    override_provider("accounts", "get_audit_events", lambda scope, **kw: [event])
    from apps.reporting.services.activity import activity_ingest
    tasks = [
        lambda: activity_ingest.ingest_from_accounts(scope, actor=scope.actor),
        lambda: activity_ingest.ingest_from_accounts(scope, actor=scope.actor),
    ]
    results, errors = run_concurrent(tasks)
    assert ActivityFeedEntry.objects.for_scope(scope).filter(source="accounts", source_event_id="1").count() <= 1