# apps/reporting/tests/concurrency/test_saved_report_set_default_race.py
import pytest

from apps.reporting.models import SavedReportDefinition
from apps.reporting.tests.factories import SavedReportDefinitionFactory

__all__ = []


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_set_default_leaves_one_default(scope, tenant, owner_user, run_concurrent):
    a = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, report_key="accounts.users.summary", is_default=False)
    b = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, report_key="accounts.users.summary", is_default=False)
    from apps.reporting.services.saved_report import saved_report_service
    tasks = [
        lambda: saved_report_service.set_default(scope, a.pk, actor=scope.actor),
        lambda: saved_report_service.set_default(scope, b.pk, actor=scope.actor),
    ]
    results, errors = run_concurrent(tasks)
    defaults = list(SavedReportDefinition.objects.for_scope(scope).filter(is_default=True))
    assert len(defaults) <= 1, f"Expected at most one default, got {len(defaults)}"


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_saved_report_create_same_key_and_name(scope, run_concurrent):
    from apps.reporting.services.saved_report import saved_report_service
    tasks = [
        lambda: saved_report_service.create(
            scope, report_key="accounts.users.summary", name="Same Name",
            actor=scope.actor,
        ),
        lambda: saved_report_service.create(
            scope, report_key="accounts.users.summary", name="Same Name",
            actor=scope.actor,
        ),
    ]
    results, errors = run_concurrent(tasks)
    successes = [r for r in results if r is not None]
    assert len(successes) <= 1, f"Expected at most one creation, got {len(successes)}"