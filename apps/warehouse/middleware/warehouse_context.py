from django.core.exceptions import ValidationError
from django.http import JsonResponse

from apps.accounts.access.platform import is_platform_superadmin
from apps.warehouse.models import Warehouse


class WarehouseContextMiddleware:
    HEADER_NAME = "HTTP_X_WAREHOUSE"
    QUERY_PARAM = "warehouse"
    EXEMPT_PATH_PREFIXES = (
        "/api/auth/",
        "/api/v1/tenants/",
        "/api/schema/",
        "/api/docs/",
        "/health/",
        "/admin/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.warehouse = None
        request.warehouse_scope = frozenset()
        if self._is_exempt(request.path):
            return self.get_response(request)
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return self.get_response(request)
        warehouse_ref = self._resolve_reference(request)
        if not warehouse_ref:
            return self.get_response(request)
        warehouse = self._resolve_warehouse(tenant, warehouse_ref)
        if warehouse is None:
            return JsonResponse(
                {"error": {"code": "warehouse_not_found", "message": "Warehouse not found.", "status": 404}},
                status=404,
            )
        request.warehouse = warehouse
        user = getattr(request, "user", None)
        if is_platform_superadmin(user):
            request.warehouse_scope = frozenset()
            return self.get_response(request)
        if user is not None and getattr(user, "is_authenticated", False):
            from apps.warehouse.services.assignment.scope import AssignmentScopeService
            scope = AssignmentScopeService.warehouse_ids_for_user(tenant, user)
            request.warehouse_scope = scope
            if scope and warehouse.pk not in scope:
                return JsonResponse(
                    {"error": {"code": "warehouse_scope_denied", "message": "You are not assigned to the target warehouse.", "status": 403}},
                    status=403,
                )
        return self.get_response(request)

    def _is_exempt(self, path):
        for prefix in self.EXEMPT_PATH_PREFIXES:
            if path.startswith(prefix):
                return True
        return False

    def _resolve_reference(self, request):
        header_value = request.META.get(self.HEADER_NAME, "").strip()
        if header_value:
            return header_value
        query_value = request.GET.get(self.QUERY_PARAM, "").strip()
        if query_value:
            return query_value
        resolver_match = getattr(request, "resolver_match", None)
        if resolver_match is None:
            from django.urls import Resolver404, resolve
            try:
                resolver_match = resolve(request.path_info)
            except Resolver404:
                resolver_match = None
        if resolver_match is not None and "warehouse_id" in resolver_match.kwargs:
            return resolver_match.kwargs["warehouse_id"]
        if resolver_match is not None and "warehouse_slug" in resolver_match.kwargs:
            return resolver_match.kwargs["warehouse_slug"]
        return None

    def _resolve_warehouse(self, tenant, reference):
        qs = Warehouse.objects.for_tenant(tenant)
        try:
            match = qs.filter(pk=reference).first()
        except (ValueError, TypeError, ValidationError):
            match = None
        if match is not None:
            return match
        return qs.filter(slug=reference).first() or qs.filter(code=reference).first()