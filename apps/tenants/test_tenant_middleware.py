from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from django.contrib.auth.models import AnonymousUser
from django.http import HttpResponse
from django.test import RequestFactory

from apps.tenants.middleware.tenant_access import TenantAccessMiddleware
from apps.tenants.middleware.tenant_context import TenantContextMiddleware


@pytest.mark.parametrize(
    "path",
    (
        "/api/t/acme/accounts/auth/login/",
        "/api/t/acme/accounts/auth/mfa/verify/",
        "/api/t/acme/accounts/auth/refresh/",
        "/api/t/acme/accounts/invitations/accept/",
    ),
)
def test_tenant_preauth_routes_allow_anonymous_requests(path):
    request = RequestFactory().post(path)
    request.tenant_slug = "acme"
    request.tenant = object()
    request.user = AnonymousUser()
    get_response = Mock(return_value=HttpResponse())

    response = TenantAccessMiddleware(get_response)(request)

    assert response.status_code == 200
    get_response.assert_called_once_with(request)


def test_tenant_context_is_resolved_before_downstream_authentication():
    request = RequestFactory().post("/api/t/acme/accounts/auth/login/")
    request.user = AnonymousUser()
    tenant = SimpleNamespace(is_active=True, is_deleted=False)
    get_response = Mock(return_value=HttpResponse())

    with patch("apps.tenants.middleware.tenant_context.resolve_tenant", return_value=tenant):
        response = TenantContextMiddleware(get_response)(request)

    assert response.status_code == 200
    assert request.tenant is tenant
    assert request.tenant_slug == "acme"
    get_response.assert_called_once_with(request)


@pytest.mark.parametrize(
    "tenant",
    (
        SimpleNamespace(is_active=False, is_deleted=False),
        SimpleNamespace(is_active=True, is_deleted=True),
    ),
)
def test_unavailable_tenant_is_rejected_before_downstream_authentication(tenant):
    request = RequestFactory().post("/api/t/acme/accounts/auth/login/")
    request.user = AnonymousUser()
    get_response = Mock(return_value=HttpResponse())

    with patch("apps.tenants.middleware.tenant_context.resolve_tenant", return_value=tenant):
        response = TenantContextMiddleware(get_response)(request)

    assert response.status_code == 403
    get_response.assert_not_called()


def test_tenant_protected_route_still_requires_authentication():
    request = RequestFactory().get("/api/t/acme/accounts/me/")
    request.tenant_slug = "acme"
    request.tenant = object()
    request.user = AnonymousUser()
    get_response = Mock(return_value=HttpResponse())

    response = TenantAccessMiddleware(get_response)(request)

    assert response.status_code == 401
    get_response.assert_not_called()
