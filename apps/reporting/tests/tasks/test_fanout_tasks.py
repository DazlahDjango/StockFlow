# apps/reporting/tests/tasks/test_fanout_tasks.py
__all__ = []


def test_fanout_rollup_daily_stock_enqueues_per_tenant(db, tenant, other_tenant, monkeypatch):
    from apps.reporting.tasks.snapshots import rollup_daily_stock as rd_module
    from apps.reporting.tasks.snapshots.fanout import fanout_rollup_daily_stock
    calls = []

    def fake_delay(tenant_id):
        calls.append(tenant_id)

    monkeypatch.setattr(rd_module.rollup_daily_stock, "delay", fake_delay, raising=False)
    result = fanout_rollup_daily_stock.apply()
    enqueued_ids = {str(tenant.pk), str(other_tenant.pk)}
    assert enqueued_ids.issubset(set(calls))
    assert result.result["enqueued"] >= 2


def test_fanout_skips_inactive_tenants(db, tenant, inactive_tenant, monkeypatch):
    from apps.reporting.tasks.snapshots import rollup_daily_stock as rd_module
    from apps.reporting.tasks.snapshots.fanout import fanout_rollup_daily_stock
    calls = []

    def fake_delay(tenant_id):
        calls.append(tenant_id)

    monkeypatch.setattr(rd_module.rollup_daily_stock, "delay", fake_delay, raising=False)
    result = fanout_rollup_daily_stock.apply()
    assert str(tenant.pk) in calls
    assert str(inactive_tenant.pk) not in calls
    assert result.result["enqueued"] == len(calls)


def test_fanout_build_activity_feed_enqueues(db, tenant, monkeypatch):
    from apps.reporting.tasks.activity import build_activity_feed as baf_module
    from apps.reporting.tasks.activity.fanout import fanout_build_activity_feed
    calls = []

    def fake_delay(tenant_id, days=None, limit=None):
        calls.append(tenant_id)

    monkeypatch.setattr(baf_module.build_activity_feed, "delay", fake_delay, raising=False)
    result = fanout_build_activity_feed.apply()
    assert str(tenant.pk) in calls