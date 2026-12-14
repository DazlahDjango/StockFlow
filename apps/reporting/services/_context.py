# apps/reporting/services/_context.py
from apps.common.services.context import current_actor, current_request, current_tenant

__all__ = ["current_actor", "current_request", "current_tenant", "current_scope", "require_scope", "require_tenant"]


def current_scope():
    request = current_request()
    if request is None:
        return None
    return getattr(request, "report_scope", None)


def require_scope():
    from apps.reporting.exceptions import ReportingTenantRequired
    scope = current_scope()
    if scope is None or getattr(scope, "tenant", None) is None:
        raise ReportingTenantRequired("A ReportScope with tenant context is required.")
    return scope


def require_tenant():
    from apps.reporting.exceptions import ReportingTenantRequired
    tenant = current_tenant()
    if tenant is None:
        raise ReportingTenantRequired("A tenant context is required.")
    return tenant