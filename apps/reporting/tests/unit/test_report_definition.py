# apps/reporting/tests/unit/test_report_definition.py
import pytest

from apps.reporting.access.report_registry import ReportDefinition

__all__ = []


def test_report_definition_valid():
    definition = ReportDefinition(
        key="accounts.users.summary",
        permission="accounts.view",
        provider="apps.reporting.services.data.accounts:get_users_summary",
    )
    assert definition.key == "accounts.users.summary"
    assert definition.permission == "accounts.view"
    assert definition.provider == "apps.reporting.services.data.accounts:get_users_summary"
    assert definition.warehouse_scope is False
    assert definition.category == ""


def test_report_definition_provider_module_and_callable():
    definition = ReportDefinition(
        key="accounts.users.summary",
        permission="accounts.view",
        provider="apps.reporting.services.data.accounts:get_users_summary",
    )
    assert definition.module_path == "apps.reporting.services.data.accounts"
    assert definition.callable_name == "get_users_summary"


def test_report_definition_missing_permission():
    with pytest.raises(ValueError, match="missing a permission code"):
        ReportDefinition(key="k", permission="", provider="mod:func")


def test_report_definition_missing_provider():
    with pytest.raises(ValueError, match="provider must be"):
        ReportDefinition(key="k", permission="p", provider="")


def test_report_definition_provider_missing_colon():
    with pytest.raises(ValueError, match="provider must be"):
        ReportDefinition(key="k", permission="p", provider="module.callable")


def test_report_definition_provider_missing_callable():
    with pytest.raises(ValueError, match="malformed"):
        ReportDefinition(key="k", permission="p", provider="module:")


def test_report_definition_provider_missing_module():
    with pytest.raises(ValueError, match="malformed"):
        ReportDefinition(key="k", permission="p", provider=":func")


def test_report_definition_is_frozen():
    definition = ReportDefinition(key="k", permission="p", provider="mod:fn")
    with pytest.raises(Exception):
        definition.key = "other"


def test_report_definition_equality():
    a = ReportDefinition(key="k", permission="p", provider="mod:fn")
    b = ReportDefinition(key="k", permission="p", provider="mod:fn")
    assert a == b


def test_report_definition_optional_fields():
    definition = ReportDefinition(
        key="k",
        permission="p",
        provider="mod:fn",
        warehouse_scope=True,
        label="L",
        category="c",
        description="d",
        tenant_settings_key="timezone",
    )
    assert definition.warehouse_scope is True
    assert definition.label == "L"
    assert definition.category == "c"
    assert definition.description == "d"
    assert definition.tenant_settings_key == "timezone"