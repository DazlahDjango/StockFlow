# apps/catalog/api/views/base.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.catalog.api.pagination import CatalogPageNumberPagination
from apps.catalog.api.permissions import CatalogPolicyPermission, CatalogTenantPermission
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.api.throttles import (
    CatalogBurstRateThrottle,
    CatalogSustainedRateThrottle,
    CatalogWriteThrottle,
)

__all__ = ["CatalogBaseViewSet"]


class CatalogBaseViewSet(ViewSet):
    permission_classes = (CatalogTenantPermission, CatalogPolicyPermission)
    pagination_class = CatalogPageNumberPagination
    throttle_classes = (
        CatalogBurstRateThrottle,
        CatalogSustainedRateThrottle,
        CatalogWriteThrottle,
    )

    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        return super().dispatch(request, *args, **kwargs)

    def get_actor(self, request):
        actor = getattr(request, "catalog_actor", None)
        if actor is None:
            actor = require_catalog_actor(request)
            request.catalog_actor = actor
        return actor

    def get_tenant(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            from apps.catalog.exceptions import CatalogPermissionDenied
            raise CatalogPermissionDenied(details={"reason": "tenant_context_missing"})
        return tenant

    def paginate(self, queryset, request):
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        if page is not None:
            return paginator.get_paginated_response(page), page
        return None, list(queryset)

    def list_response(self, serializer_class, queryset, request, context=None):
        response, page = self.paginate(queryset, request)
        if response is not None:
            response.data["results"] = serializer_class(page, many=True, context=context or {}).data
            return response
        return Response(serializer_class(page, many=True, context=context or {}).data)

    def get_serializer_context(self, request):
        return {
            "request": request,
            "tenant": self.get_tenant(request),
            "actor": self.get_actor(request),
        }

    def detail_not_found(self, *, code="catalog_not_found", message="Resource not found.", details=None):
        return Response(
            {"error": {"code": code, "message": message, "status": status.HTTP_404_NOT_FOUND, **({"details": details} if details else {})}},
            status=status.HTTP_404_NOT_FOUND,
        )

    @action(detail=False, methods=["get"], url_path="options")
    def options_list(self, request):
        return Response({"detail": "Not implemented on base view."})