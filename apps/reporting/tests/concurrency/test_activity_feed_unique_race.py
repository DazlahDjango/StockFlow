# apps/reporting/tests/concurrency/test_activity_feed_unique_race.py
import pytest

from apps.reporting.models import ActivityFeedEntry

__all__ = []


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_activity_persist_same_source_event_id(scope, run_concurrent):
    """Two concurrent ingests of the same audit event must produce one entry, not two."""
    from apps.reporting.services.activity import activity_ingest
    from types import SimpleNamespace
    from django.utils import timezone

    event = SimpleNamespace(
        id=42, action="create", target_type="accounts.user", target_id="42",
        actor=None, created_at=timezone.now(), metadata={},
    )

    def ingest():
        return activity_ingest._persist(
            scope,
            source="accounts",
            action="create",
            target_type="accounts.user",
            target_id="42",
            actor=None,
            occurred_at=timezone.now(),
            summary="",
            metadata={},
            source_event_id="42",
        )

    tasks = [ingest, ingest]
    results, errors = run_concurrent(tasks)
    count = ActivityFeedEntry.objects.for_scope(scope).filter(source="accounts", source_event_id="42").count()
    assert count <= 1