# apps/sales/selectors/base.py

from apps.sales.access.assertions import SalesAssertions

__all__ = ["SalesSelector"]


class SalesSelector:
    @staticmethod
    def ensure_actor(actor):
        if actor is None or not getattr(actor, "is_authenticated", False):
            SalesAssertions.assert_tenant(actor, None)
        return actor

    @staticmethod
    def assert_tenant(actor):
        if actor is None or not getattr(actor, "tenant_id", None):
            SalesAssertions.assert_tenant(actor, None)
        return actor