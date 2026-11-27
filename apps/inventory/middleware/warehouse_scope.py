from apps.inventory.access.assertions import InventoryAssertions

__all__ = ["WarehouseScopeMiddleware", "WAREHOUSE_SCOPE_KEY"]

WAREHOUSE_SCOPE_KEY = "inventory.warehouse_scope"


class WarehouseScopeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        scope = self.resolve_scope(request)
        if scope is not None:
            setattr(request, WAREHOUSE_SCOPE_KEY, scope)
        return self.get_response(request)

    @staticmethod
    def resolve_scope(request):
        from apps.accounts.access.actor import ActorResolver
        actor = ActorResolver.resolve(request)
        if actor is None or not actor.is_authenticated:
            return None
        warehouse_ids = getattr(request, "warehouse_ids", None)
        if warehouse_ids is None:
            return None
        try:
            return tuple(str(wid) for wid in warehouse_ids)
        except TypeError:
            return None

    @staticmethod
    def get_scope(request):
        return getattr(request, WAREHOUSE_SCOPE_KEY, None)

    @staticmethod
    def is_warehouse_allowed(request, warehouse):
        scope = WarehouseScopeMiddleware.get_scope(request)
        if scope is None:
            return True
        if warehouse is None:
            return False
        return str(getattr(warehouse, "pk", warehouse)) in scope

    @staticmethod
    def assert_warehouse_allowed(request, warehouse):
        if not WarehouseScopeMiddleware.is_warehouse_allowed(request, warehouse):
            InventoryAssertions.assert_warehouse_in_tenant(getattr(request, "user", None), warehouse)