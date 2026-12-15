# apps/reporting/tests/services/dashboard/test_recent_activity_service.py
from types import SimpleNamespace
from django.utils import timezone

from apps.reporting.services.dashboard import recent_activity_service

__all__ = []


def test_recent_activity_shapes_rows(scope, override_provider):
    entry = SimpleNamespace(
        pk=1, source="accounts", action="user_created", target_type="accounts.user",
        target_id="42", actor_id=99, occurred_at=timezone.now(),
        summary="", is_read=False,
    )
    override_provider("reporting", "get_activity_feed_entries", lambda scope, **kw: [entry])
    data = recent_activity_service.build(scope, limit=20)
    assert len(data["rows"]) == 1
    assert data["rows"][0]["source"] == "accounts"
    assert data["rows"][0]["actor_id"] == "99"
    assert data["rows"][0]["is_read"] is False


def test_recent_activity_empty(scope, override_provider):
    override_provider("reporting", "get_activity_feed_entries", lambda scope, **kw: [])
    data = recent_activity_service.build(scope)
    assert data["rows"] == []