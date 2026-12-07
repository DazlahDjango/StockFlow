# apps/sales/middleware/sales_context.py

from dataclasses import dataclass, field

from django.utils.deprecation import MiddlewareMixin

__all__ = ["SalesContextMiddleware", "SalesContext"]


@dataclass(frozen=True)
class SalesContext:
    tenant_id: str = ""
    actor_user_id: str = ""
    is_tenant_admin: bool = False
    is_platform_admin: bool = False
    warehouse_ids: frozenset = field(default_factory=frozenset)
    request_id: str = ""
    correlation_id: str = ""

    def is_warehouse_scoped(self):
        return bool(self.warehouse_ids)

    def can_access_warehouse(self, warehouse_id):
        if not self.warehouse_ids:
            return True
        if warehouse_id is None:
            return False
        return str(warehouse_id) in {str(w) for w in self.warehouse_ids}


class SalesContextMiddleware(MiddlewareMixin):
    SALES_CONTEXT_KEY = "sales.context"
    CORRELATION_HEADER = "HTTP_X_CORRELATION_ID"
    REQUEST_ID_HEADER = "HTTP_X_REQUEST_ID"

    def __init__(self, get_response=None):
        self.get_response = get_response
        super().__init__(get_response)

    def __call__(self, request):
        if self.get_response is None:
            return None
        context = self._build_context(request)
        setattr(request, self.SALES_CONTEXT_KEY, context)
        response = self.get_response(request)
        return response

    def process_request(self, request):
        if getattr(request, self.SALES_CONTEXT_KEY, None) is None:
            context = self._build_context(request)
            setattr(request, self.SALES_CONTEXT_KEY, context)
        return None

    def process_response(self, request, response):
        return response

    def _build_context(self, request):
        from apps.sales.access.actor import resolve_sales_actor
        actor = resolve_sales_actor(request)
        tenant = getattr(request, "tenant", None)
        user = getattr(request, "user", None)
        tenant_id = str(getattr(tenant, "pk", "") or "")
        actor_user_id = str(getattr(user, "pk", "") or "")
        warehouse_ids = frozenset(getattr(actor, "warehouse_ids", None) or [])
        is_tenant_admin = bool(getattr(actor, "is_tenant_admin", False))
        is_platform_admin = bool(getattr(actor, "is_platform_admin", False))
        correlation_id = (request.META.get(self.CORRELATION_HEADER) or "").strip()
        request_id = (request.META.get(self.REQUEST_ID_HEADER) or "").strip()
        return SalesContext(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            is_tenant_admin=is_tenant_admin,
            is_platform_admin=is_platform_admin,
            warehouse_ids=warehouse_ids,
            request_id=request_id,
            correlation_id=correlation_id,
        )

    @classmethod
    def get_context(cls, request):
        return getattr(request, cls.SALES_CONTEXT_KEY, None)