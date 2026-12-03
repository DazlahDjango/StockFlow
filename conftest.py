import os
import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")


@pytest.fixture(autouse=True)
def _reset_tenant_context():
    from apps.common.services.context import _actor_var, _request_var, _tenant_var
    _request_var.set(None)
    _actor_var.set(None)
    _tenant_var.set(None)
    yield


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="owner@test.local", username="owner", password="test-pass-123")


@pytest.fixture
def other_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="other@test.local", username="other", password="test-pass-123")


@pytest.fixture
def third_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="third@test.local", username="third", password="test-pass-123")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="test-tenant", name="Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="other-tenant", name="Other Tenant")


@pytest.fixture
def actor_membership(tenant, owner_user):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.resolve_for(owner_user, tenant)