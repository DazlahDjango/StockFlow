# apps/reporting/tests/services/saved_report/test_saved_report_service.py
import pytest

from apps.reporting.exceptions import ReportingSavedReportNotFound
from apps.reporting.models import SavedReportDefinition
from apps.reporting.services.saved_report import saved_report_service
from apps.reporting.tests.factories import SavedReportDefinitionFactory

__all__ = []


def test_create_saved_report(scope, owner_user):
    saved = saved_report_service.create(
        scope,
        report_key="accounts.users.summary",
        name="My users report",
        description="Monthly check",
        category="accounts",
        visibility="private",
        parameters={"days": 30},
        filters={"status": "active"},
        actor=scope.actor,
    )
    assert saved.pk is not None
    assert saved.tenant_id == scope.tenant_id
    assert saved.owner_id == owner_user.pk
    assert saved.report_key == "accounts.users.summary"
    assert saved.name == "My users report"


def test_create_saved_report_unknown_key_raises(scope):
    with pytest.raises(Exception):
        saved_report_service.create(
            scope,
            report_key="does.not.exist",
            name="Bad key",
            actor=scope.actor,
        )


def test_create_saved_report_empty_name_raises(scope):
    with pytest.raises(Exception):
        saved_report_service.create(
            scope,
            report_key="accounts.users.summary",
            name="",
            actor=scope.actor,
        )


def test_list_saved_returns_only_own_tenant(scope, tenant, other_tenant):
    own = SavedReportDefinitionFactory(tenant=tenant)
    other = SavedReportDefinitionFactory(tenant=other_tenant)
    saved = list(saved_report_service.list_saved(scope))
    ids = {s.pk for s in saved}
    assert own.pk in ids
    assert other.pk not in ids


def test_list_saved_by_report_key(scope, tenant):
    SavedReportDefinitionFactory(tenant=tenant, report_key="accounts.users.summary")
    SavedReportDefinitionFactory(tenant=tenant, report_key="accounts.mfa.summary")
    saved = list(saved_report_service.list_saved(scope, report_key="accounts.mfa.summary"))
    assert len(saved) == 1
    assert saved[0].report_key == "accounts.mfa.summary"


def test_get_saved_report_unknown_raises(scope):
    with pytest.raises(ReportingSavedReportNotFound):
        saved_report_service.get(scope, 999999)


def test_update_saved_report(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, name="Old name", description="Old")
    updated = saved_report_service.update(
        scope, saved.pk,
        name="New name",
        description="New description",
        actor=scope.actor,
    )
    assert updated.name == "New name"
    assert updated.description == "New description"


def test_update_saved_report_non_owner_raises(scope, tenant, other_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=other_user)
    with pytest.raises(Exception):
        saved_report_service.update(scope, saved.pk, name="Hacked", actor=scope.actor)


def test_delete_saved_report_soft_deletes(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user)
    result = saved_report_service.delete(scope, saved.pk, actor=scope.actor)
    assert result is True
    saved.refresh_from_db()
    assert saved.is_deleted is True


def test_restore_saved_report(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, is_deleted=True)
    restored = saved_report_service.restore(scope, saved.pk, actor=scope.actor)
    assert restored.is_deleted is False


def test_share_saved_report_with_tenant(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, visibility="private")
    shared = saved_report_service.share(scope, saved.pk, roles=None, actor=scope.actor)
    assert shared.visibility == "tenant"


def test_share_saved_report_with_roles(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user)
    shared = saved_report_service.share(scope, saved.pk, roles=["inventory_controller"], actor=scope.actor)
    assert shared.visibility == "role"
    assert shared.shared_with_roles == ["inventory_controller"]


def test_unshare_saved_report(scope, tenant, owner_user):
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, visibility="tenant")
    unshared = saved_report_service.unshare(scope, saved.pk, actor=scope.actor)
    assert unshared.visibility == "private"


def test_set_default_clears_other_defaults(scope, tenant, owner_user):
    first = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, report_key="accounts.users.summary", is_default=True)
    second = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, report_key="accounts.users.summary", is_default=False)
    saved_report_service.set_default(scope, second.pk, actor=scope.actor)
    first.refresh_from_db()
    second.refresh_from_db()
    assert first.is_default is False
    assert second.is_default is True


def test_run_saved_report_returns_result_and_records_run(scope, tenant, owner_user, override_provider):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 42})
    saved = SavedReportDefinitionFactory(
        tenant=tenant, owner=owner_user, report_key="accounts.users.summary", parameters={"days": 30},
    )
    result = saved_report_service.run(scope, saved.pk, actor=scope.actor)
    assert result == {"total": 42}
    saved.refresh_from_db()
    assert saved.run_count == 1
    assert saved.last_run_at is not None