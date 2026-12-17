from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.accounts.access.actor import ActorResolver
from apps.inventory.api.exceptions import inventory_exception_handler
from apps.inventory.api.permissions import InventoryIsAuthenticated, TenantScopedObjectMixin
from apps.inventory.middleware.warehouse_scope import WarehouseScopeMiddleware

__all__ = ["InventoryBaseViewSet", "InventoryReadOnlyViewSet", "InventoryAPIViewMixin"]


class InventoryAPIViewMixin(TenantScopedObjectMixin):
    permission_classes = (InventoryIsAuthenticated,)

    def get_exception_handler(self):
        return inventory_exception_handler

    def get_actor(self):
        return ActorResolver.resolve(self.request)

    def get_tenant(self):
        actor = self.get_actor()
        return getattr(actor, "tenant_id", None)

    def get_tenant_object(self):
        return getattr(self.request, "tenant", None)

    def filter_by_warehouse_scope(self, queryset):
        return WarehouseScopeMiddleware.filter_by_warehouse_scope(queryset, self.request) if hasattr(WarehouseScopeMiddleware, "filter_by_warehouse_scope") else queryset

    def success(self, data=None, *, status_code=status.HTTP_200_OK, meta=None):
        payload = {"success": True, "data": data}
        if meta is not None:
            payload["meta"] = meta
        return Response(payload, status=status_code)

    def created(self, data=None, *, meta=None):
        return self.success(data=data, status_code=status.HTTP_201_CREATED, meta=meta)

    def no_content(self):
        return Response(status=status.HTTP_204_NO_CONTENT)


class InventoryBaseViewSet(InventoryAPIViewMixin, viewsets.GenericViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        return self.filter_by_tenant(queryset, self.request)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is None:
            return self.success(self.get_serializer(queryset, many=True).data)

        paginator = self.paginator
        page_info = paginator.page
        meta = {
            "page": page_info.number,
            "page_size": page_info.paginator.per_page,
            "total_count": page_info.paginator.count,
            "total_pages": page_info.paginator.num_pages,
            "next": paginator.get_next_link(),
            "previous": paginator.get_previous_link(),
        }
        return self.success(self.get_serializer(page, many=True).data, meta=meta)

    def retrieve(self, request, *args, **kwargs):
        return self.success(self.get_serializer(self.get_object()).data)


class InventoryReadOnlyViewSet(InventoryAPIViewMixin, viewsets.ReadOnlyModelViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        return self.filter_by_tenant(queryset, self.request)