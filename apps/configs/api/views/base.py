from __future__ import annotations

from typing import Any

from django.db.models import QuerySet
from rest_framework import status
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.configs.access.actor import ConfigsActor
from apps.configs.api.permissions import IsAuthenticatedPlatformUser, IsPlatformSuperadmin
from apps.configs.exceptions import ConfigsError
from apps.configs.utils import generate_correlation_id


def actor_from_request(request: Any) -> ConfigsActor:
    return ConfigsActor.from_request(request, correlation_id=getattr(request, "correlation_id", "") or generate_correlation_id())


def envelope(*, data: Any = None, status_code: int = status.HTTP_200_OK, meta: dict[str, Any] | None = None) -> Response:
    payload: dict[str, Any] = {}
    if data is not None:
        payload["data"] = data
    if meta:
        payload["meta"] = meta
    return Response(payload, status=status_code)


def paginated_envelope(*, items: Any, total: int, page: int = 1, page_size: int = 50, meta: dict[str, Any] | None = None) -> Response:
    payload: dict[str, Any] = {"count": total, "page": page, "page_size": page_size, "total_pages": (total + page_size - 1) // page_size if page_size else 0, "results": items}
    if meta:
        payload["meta"] = meta
    return Response(payload)


class PlatformViewMixin:
    permission_classes = [IsAuthenticatedPlatformUser, IsPlatformSuperadmin]

    def get_actor(self) -> ConfigsActor:
        return actor_from_request(self.request)

    def get_correlation_id(self) -> str:
        return getattr(self.request, "correlation_id", "") or generate_correlation_id()

    def get_tenant_id(self) -> str:
        value = self.request.query_params.get("tenant_id") if hasattr(self.request, "query_params") else None
        return value or ""

    def get_boolean_param(self, name: str, default: bool = False) -> bool:
        raw = self.request.query_params.get(name) if hasattr(self.request, "query_params") else None
        if raw is None:
            return default
        return raw.lower() in ("1", "true", "yes", "on")

    def get_int_param(self, name: str, default: int | None = None, *, minimum: int | None = None, maximum: int | None = None) -> int | None:
        raw = self.request.query_params.get(name) if hasattr(self.request, "query_params") else None
        if raw is None:
            return default
        try:
            value = int(raw)
        except (TypeError, ValueError):
            return default
        if minimum is not None and value < minimum:
            value = minimum
        if maximum is not None and value > maximum:
            value = maximum
        return value


class PlatformAPIView(PlatformViewMixin, APIView):
    pass


class PlatformListAPIView(PlatformViewMixin, APIView):
    model: Any = None
    filterset_class: Any = None
    serializer_class: Any = None

    def get_queryset(self) -> QuerySet:
        if self.model is None:
            return QuerySet()
        return self.model.objects.all()

    def apply_filters(self, queryset: QuerySet) -> QuerySet:
        if self.filterset_class is None:
            return queryset
        filterset = self.filterset_class(data=self.request.query_params, queryset=queryset)
        if filterset.is_valid():
            return filterset.qs
        return queryset

    def paginate(self, queryset: QuerySet) -> tuple[list[Any], int, int, int]:
        page = self.get_int_param("page", 1, minimum=1) or 1
        page_size = self.get_int_param("page_size", 50, minimum=1, maximum=500) or 50
        total = queryset.count()
        offset = (page - 1) * page_size
        items = list(queryset[offset:offset + page_size])
        return items, total, page, page_size