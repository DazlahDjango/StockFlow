# apps/reporting/tests/isolation/conftest.py
import pytest

__all__ = []


@pytest.fixture(autouse=True)
def bind_scope_actor(request):
    if "scope" not in request.fixturenames:
        yield
        return

    from apps.common.services.context import request_context

    scope = request.getfixturevalue("scope")
    with request_context(actor=scope.actor, tenant=scope.tenant):
        yield


@pytest.fixture
def tenant_client(api_client_for, owner_user):
    return api_client_for(owner_user)


@pytest.fixture
def tenant_base_url(tenant):
    return f"/api/t/{tenant.slug}/reporting"


@pytest.fixture
def other_tenant_base_url(other_tenant):
    return f"/api/t/{other_tenant.slug}/reporting"


@pytest.fixture
def two_scopes(scope, other_scope):
    return scope, other_scope


@pytest.fixture
def two_actors(actor, other_actor):
    return actor, other_actor


@pytest.fixture
def scoped_actor(tenant, owner_user, reporting_warehouse):
    """Non-admin actor assigned only to reporting_warehouse."""
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.reporting.access.policies import REPORTING_POLICIES
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(perm for policy in REPORTING_POLICIES for perm in policy.required_permissions)
    UserWarehouseAssignment.objects.create(
        tenant=tenant, warehouse=reporting_warehouse, user=owner_user,
        role=AssignmentRole.OPERATOR, status=AssignmentStatus.ACTIVE, is_primary=True,
        created_by=owner_user, updated_by=owner_user,
    )
    return Actor(
        user_id=str(owner_user.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner_user.email,
        user_type=owner_user.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=False,
        is_tenant_admin=False,
    )


@pytest.fixture
def scoped_scope(tenant, scoped_actor, reporting_warehouse):
    from apps.reporting.access.report_scope import build_report_scope
    return build_report_scope(
        tenant=tenant, actor=scoped_actor,
        warehouse_ids=[reporting_warehouse.pk],
        timezone_name="UTC",
    )