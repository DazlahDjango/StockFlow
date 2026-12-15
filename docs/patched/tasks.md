Part 1 — the system=True patch (production code)
The run_report and snapshot writers gain a system: bool = False kwarg. When True, they skip the actor auth check (the scope is trusted because it came from persisted data) but still assert_scope — the tenant-boundary check stays. Everything downstream is unchanged.

inside:
apps/reporting/services/execution/report_executor.py

Snapshot writers (daily_stock_snapshot.py etc.) — each upsert_for_tenant gets the same system=False kwarg and the assert_actor_can_view call is conditional. The pattern is identical across all 6 files, so here's daily_stock_snapshot.py patched; the other five follow the same shape (add system=False to the signature, wrap the guard call in if not system, pass system through build_range / build_for_date / delete_for_date):

# apps/reporting/services/snapshot/daily_stock_snapshot.py — patched (upsert_for_tenant)
@transaction.atomic
def upsert_for_tenant(scope, snapshot_date, *, actor=None, system=False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    rows = _snapshot_rows(scope, snapshot_date, actor=actor)