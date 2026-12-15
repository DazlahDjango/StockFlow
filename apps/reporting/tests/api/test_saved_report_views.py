# apps/reporting/tests/api/test_saved_report_views.py
import pytest

from apps.reporting.models import SavedReportDefinition

__all__ = []


def test_saved_report_list_empty(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/")
    assert response.status_code == 200
    assert response_data(response) == []


def test_saved_report_create_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    response = tenant_client.post(
        f"{tenant_base_url}/saved-reports/",
        data={
            "report_key": "accounts.users.summary",
            "name": "My users",
            "description": "Monthly check",
            "category": "accounts",
            "visibility": "private",
            "parameters": {"days": 30},
        },
        format="json",
    )
    assert response.status_code == 201
    data = response_data(response)
    assert data["report_key"] == "accounts.users.summary"
    assert data["name"] == "My users"
    assert SavedReportDefinition.objects.filter(tenant=tenant, name="My users").exists()


def test_saved_report_create_unknown_key_400(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/saved-reports/",
        data={"report_key": "does.not.exist", "name": "Bad"},
        format="json",
    )
    assert response.status_code == 400


def test_saved_report_create_empty_name_400(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/saved-reports/",
        data={"report_key": "accounts.users.summary", "name": ""},
        format="json",
    )
    assert response.status_code == 400


def test_saved_report_detail_get_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user)
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/{saved.pk}/")
    assert response.status_code == 200
    assert response_data(response)["id"] == saved.pk


def test_saved_report_detail_get_404(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/999999/")
    assert response.status_code == 404


def test_saved_report_patch_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, name="Old name")
    response = tenant_client.patch(
        f"{tenant_base_url}/saved-reports/{saved.pk}/",
        data={"name": "New name"},
        format="json",
    )
    assert response.status_code == 200
    assert response_data(response)["name"] == "New name"


def test_saved_report_delete_ok(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user)
    response = tenant_client.delete(f"{tenant_base_url}/saved-reports/{saved.pk}/")
    assert response.status_code == 204
    saved.refresh_from_db()
    assert saved.is_deleted is True


def test_saved_report_share_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, visibility="private")
    response = tenant_client.post(
        f"{tenant_base_url}/saved-reports/{saved.pk}/share/",
        data={"roles": ["inventory_controller"]},
        format="json",
    )
    assert response.status_code == 200
    data = response_data(response)
    assert data["visibility"] == "role"
    assert data["shared_with_roles"] == ["inventory_controller"]


def test_saved_report_unshare_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, visibility="tenant")
    response = tenant_client.post(f"{tenant_base_url}/saved-reports/{saved.pk}/unshare/")
    assert response.status_code == 200
    assert response_data(response)["visibility"] == "private"


def test_saved_report_set_default_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user, is_default=False)
    response = tenant_client.post(f"{tenant_base_url}/saved-reports/{saved.pk}/set-default/")
    assert response.status_code == 200
    assert response_data(response)["is_default"] is True


def test_saved_report_run_ok(tenant_client, tenant_base_url, tenant, owner_user, override_provider, response_data):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 7})
    saved = SavedReportDefinitionFactory(
        tenant=tenant, owner=owner_user,
        report_key="accounts.users.summary", parameters={"days": 30},
    )
    response = tenant_client.post(f"{tenant_base_url}/saved-reports/{saved.pk}/run/")
    assert response.status_code == 200
    data = response_data(response)
    assert data["result"] == {"total": 7}