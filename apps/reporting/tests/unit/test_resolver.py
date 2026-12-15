# apps/reporting/tests/unit/test_resolver.py
import pytest

from apps.reporting.exceptions import (
    ReportingProviderInvalid,
    ReportingProviderNotFound,
    ReportingReportNotFound,
)
from apps.reporting.services.access.resolver import (
    has_definition,
    list_definitions,
    resolve_callable,
    resolve_definition,
    resolve_provider,
)

__all__ = []


def test_has_definition_true_for_registered():
    assert has_definition("accounts.users.summary") is True


def test_has_definition_false_for_unknown():
    assert has_definition("does.not.exist") is False


def test_resolve_definition_ok():
    definition = resolve_definition("accounts.users.summary")
    assert definition.key == "accounts.users.summary"
    assert definition.permission == "account.view"


def test_resolve_definition_missing_key():
    with pytest.raises(ReportingReportNotFound):
        resolve_definition("")


def test_resolve_definition_unknown_key():
    with pytest.raises(ReportingReportNotFound):
        resolve_definition("does.not.exist")


def test_resolve_provider_ok():
    func = resolve_provider("accounts.users.summary")
    assert callable(func)
    assert func.__name__ == "get_users_summary"


def test_resolve_callable_returns_definition_and_provider():
    definition, func = resolve_callable("accounts.users.summary")
    assert definition.key == "accounts.users.summary"
    assert callable(func)


def test_list_definitions_by_category():
    definitions = list_definitions(category="accounts")
    assert len(definitions) > 0
    assert all(d.category == "accounts" for d in definitions)


def test_list_definitions_by_permission():
    definitions = list_definitions(permission="account.view")
    assert len(definitions) > 0
    assert all(d.permission == "account.view" for d in definitions)