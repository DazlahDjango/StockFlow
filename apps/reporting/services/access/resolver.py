# apps/reporting/services/access/resolver.py
from apps.reporting.access.report_registry import ReportRegistry, resolve_report_provider as _resolve_provider
from apps.reporting.exceptions import (
    ReportingProviderInvalid,
    ReportingProviderNotFound,
    ReportingReportNotFound,
)

__all__ = ["resolve_definition", "resolve_provider", "resolve_callable", "list_definitions", "has_definition"]


def has_definition(key):
    return ReportRegistry.has(key)


def list_definitions(*, category=None, permission=None):
    return ReportRegistry.list(category=category, permission=permission)


def resolve_definition(key):
    if not key:
        raise ReportingReportNotFound("Report key is required.")
    try:
        return ReportRegistry.get(key)
    except KeyError:
        raise ReportingReportNotFound(f"Unknown report key: {key!r}.", details={"report_key": key})


def resolve_provider(key):
    definition = resolve_definition(key)
    try:
        return _resolve_provider(key)
    except ImportError as exc:
        raise ReportingProviderNotFound(f"Provider module not found for report {key!r}: {exc}.", details={"report_key": key, "provider": definition.provider})
    except AttributeError as exc:
        raise ReportingProviderInvalid(f"Provider callable not found for report {key!r}: {exc}.", details={"report_key": key, "provider": definition.provider})


def resolve_callable(key):
    definition = resolve_definition(key)
    provider = resolve_provider(key)
    if not callable(provider):
        raise ReportingProviderInvalid(f"Provider for report {key!r} is not callable.", details={"report_key": key, "provider": definition.provider})
    return definition, provider