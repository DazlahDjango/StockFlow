# apps/reporting/tests/unit/test_registry.py
import pytest

from apps.reporting.access.report_registry import (
    ReportDefinition,
    ReportRegistry,
    get_report_definition,
    list_report_definitions,
    resolve_report_provider,
)

__all__ = []


@pytest.fixture
def fresh_registry():
    ReportRegistry.clear()
    yield
    from apps.reporting.access.report_registry import register_all_report_definitions
    register_all_report_definitions()


def test_register_and_get(fresh_registry):
    definition = ReportDefinition(key="test.one", permission="test.view", provider="apps.reporting.services.data.accounts:get_users_summary")
    ReportRegistry.register(definition)
    assert ReportRegistry.has("test.one")
    assert ReportRegistry.get("test.one") == definition


def test_register_duplicate_raises(fresh_registry):
    definition = ReportDefinition(key="test.dup", permission="test.view", provider="apps.reporting.services.data.accounts:get_users_summary")
    ReportRegistry.register(definition)
    with pytest.raises(ValueError, match="Duplicate report key"):
        ReportRegistry.register(definition)


def test_get_unknown_raises(fresh_registry):
    with pytest.raises(KeyError):
        ReportRegistry.get("does.not.exist")


def test_has_returns_false_for_unknown(fresh_registry):
    assert ReportRegistry.has("does.not.exist") is False


def test_list_by_category(fresh_registry):
    ReportRegistry.register(ReportDefinition(key="test.a", permission="p", provider="mod:fn", category="a"))
    ReportRegistry.register(ReportDefinition(key="test.b", permission="p", provider="mod:fn", category="b"))
    ReportRegistry.register(ReportDefinition(key="test.c", permission="p", provider="mod:fn", category="a"))
    a_keys = [d.key for d in ReportRegistry.list(category="a")]
    assert set(a_keys) == {"test.a", "test.c"}


def test_list_by_permission(fresh_registry):
    ReportRegistry.register(ReportDefinition(key="test.a", permission="perm.a", provider="mod:fn"))
    ReportRegistry.register(ReportDefinition(key="test.b", permission="perm.b", provider="mod:fn"))
    keys = [d.key for d in ReportRegistry.list(permission="perm.a")]
    assert keys == ["test.a"]


def test_clear_empties_registry(fresh_registry):
    ReportRegistry.register(ReportDefinition(key="test.only", permission="p", provider="mod:fn"))
    assert ReportRegistry.has("test.only")
    ReportRegistry.clear()
    assert ReportRegistry.has("test.only") is False


def test_get_report_definition_helper(fresh_registry):
    ReportRegistry.register(ReportDefinition(key="test.helper", permission="p", provider="mod:fn"))
    assert get_report_definition("test.helper").key == "test.helper"


def test_list_report_definitions_helper(fresh_registry):
    ReportRegistry.register(ReportDefinition(key="test.helper", permission="p", provider="mod:fn", category="x"))
    result = list_report_definitions(category="x")
    assert any(d.key == "test.helper" for d in result)


def test_resolve_report_provider_resolves_importable(fresh_registry):
    ReportRegistry.register(ReportDefinition(
        key="test.importable",
        permission="p",
        provider="apps.reporting.services.data.accounts:get_users_summary",
    ))
    func = resolve_report_provider("test.importable")
    assert callable(func)
    assert func.__name__ == "get_users_summary"


def test_resolve_report_provider_unknown_key(fresh_registry):
    with pytest.raises(KeyError):
        resolve_report_provider("does.not.exist")


def test_resolve_report_provider_import_error(fresh_registry):
    ReportRegistry.register(ReportDefinition(
        key="test.broken",
        permission="p",
        provider="apps.reporting.services.data.nonexistent:get_thing",
    ))
    with pytest.raises(ImportError):
        resolve_report_provider("test.broken")


def test_resolve_report_provider_missing_callable(fresh_registry):
    ReportRegistry.register(ReportDefinition(
        key="test.missing_callable",
        permission="p",
        provider="apps.reporting.services.data.accounts:does_not_exist",
    ))
    with pytest.raises(AttributeError):
        resolve_report_provider("test.missing_callable")