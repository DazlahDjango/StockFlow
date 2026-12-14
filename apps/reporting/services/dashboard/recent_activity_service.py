# apps/reporting/services/dashboard/recent_activity_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import reporting as reporting_data

__all__ = ["build"]


def build(scope, *, limit=20):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.dashboard.view")
    entries = reporting_data.get_activity_feed_entries(scope, limit=limit)
    rows = []
    for entry in entries:
        rows.append({
            "id": str(entry.pk),
            "source": entry.source,
            "action": entry.action,
            "target_type": entry.target_type,
            "target_id": entry.target_id,
            "actor_id": str(entry.actor_id) if entry.actor_id else None,
            "occurred_at": entry.occurred_at.isoformat() if entry.occurred_at else None,
            "summary": entry.summary,
            "is_read": entry.is_read,
        })
    return {"rows": rows}