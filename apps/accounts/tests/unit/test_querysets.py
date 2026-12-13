import pytest
from apps.accounts.models import Role, User
from apps.accounts.querysets.user import UserQuerySet
from apps.accounts.querysets.base import TenantScopedQuerySet


class TestUserQuerySet:
    def test_for_tenant_none_returns_none(self, db):
        # If tenant is None, it should fail closed (return no records)
        qs = UserQuerySet(model=User, using="default")
        assert qs.for_tenant(None).query.is_empty()
        assert qs.for_tenant_id(None).query.is_empty()

    def test_for_tenant_id_none_returns_none(self, db):
        qs = UserQuerySet(model=User, using="default")
        assert qs.for_tenant_id(None).query.is_empty()


class TestTenantScopedQuerySet:
    def test_for_tenant_fail_closed(self, db):
        qs = TenantScopedQuerySet(model=Role, using="default")
        assert qs.for_tenant(None).query.is_empty()
        assert qs.for_tenant_id(None).query.is_empty()

    def test_tenant_alive_and_deleted(self, db):
        qs = TenantScopedQuerySet(model=Role, using="default")
        alive = qs.for_tenant(None).alive()
        deleted = qs.for_tenant(None).deleted()
        assert alive.query.is_empty()
        assert deleted.query.is_empty()