# apps/sales/api/views/sales_note.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.sales_note import SalesNoteFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.api.permissions.note import (
    CanCreateNotes,
    CanDeleteNotes,
    CanEditNotes,
    CanViewNotes,
)
from apps.sales.api.serializers.sales_note import (
    SalesNoteCreateSerializer,
    SalesNoteDetailSerializer,
    SalesNoteListSerializer,
    SalesNoteUpdateSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import SalesNotFound
from apps.sales.models import SalesNote

__all__ = ["SalesNoteViewSet"]


class SalesNoteViewSet(SalesBaseViewSet):
    queryset = SalesNote.objects.none()
    serializer_class = SalesNoteDetailSerializer
    pagination_class = SalesPagination
    filterset_class = SalesNoteFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewNotes()]
        if self.action == "create":
            return [CanCreateNotes()]
        if self.action in {"partial_update"}:
            return [CanEditNotes()]
        if self.action == "destroy":
            return [CanDeleteNotes()]
        return [CanViewNotes()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def _qs(self):
        actor = self._actor()
        if actor is None or not getattr(actor, "tenant_id", None):
            return SalesNote.objects.none()
        qs = SalesNote.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.note_queryset(qs, actor)

    def list(self, request, *args, **kwargs):
        qs = self._qs()
        filters = request.query_params.dict()
        if filters.get("order_id"):
            qs = qs.filter(order_id=filters["order_id"])
        if filters.get("customer_id"):
            qs = qs.filter(customer_id=filters["customer_id"])
        if filters.get("note_type"):
            qs = qs.filter(note_type=filters["note_type"])
        if filters.get("visibility"):
            qs = qs.filter(visibility=filters["visibility"])
        if filters.get("pinned") in {"true", "True", "1"}:
            qs = qs.filter(pinned=True)
        page = self.paginate_queryset(qs)
        serializer = SalesNoteListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        note = self._qs().filter(pk=pk).first()
        if note is None:
            raise SalesNotFound("Sales note not found.")
        return Response(SalesNoteDetailSerializer(note, context={"request": request}).data)

    def create(self, request):
        serializer = SalesNoteCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        note = serializer.save()
        return Response(SalesNoteDetailSerializer(note, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        note = self._qs().filter(pk=pk).first()
        if note is None:
            raise SalesNotFound("Sales note not found.")
        serializer = SalesNoteUpdateSerializer(note, data=request.data, context={"request": request}, partial=True)
        serializer.is_valid(raise_exception=True)
        note = serializer.save()
        return Response(SalesNoteDetailSerializer(note, context={"request": request}).data)

    def destroy(self, request, pk=None):
        note = self._qs().filter(pk=pk).first()
        if note is None:
            raise SalesNotFound("Sales note not found.")
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        from apps.sales.services.sales_audit.sales_audit import SalesAudit
        SalesAssertions.assert_policy(self._actor(), SalesPolicyCode.NOTE_DELETE)
        SalesAssertions.assert_note_in_tenant(self._actor(), note)
        note.soft_delete(by=self._actor().user)
        SalesAudit.record_note(note=note, actor=self._actor().user_id, event_code="sales.note_deleted", request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="pin")
    def pin(self, request, pk=None):
        note = self._qs().filter(pk=pk).first()
        if note is None:
            raise SalesNotFound("Sales note not found.")
        note.pinned = True
        note.updated_by_id = self._actor().user_id
        note.save(update_fields=["pinned", "updated_by", "updated_at"])
        return Response(SalesNoteDetailSerializer(note, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="unpin")
    def unpin(self, request, pk=None):
        note = self._qs().filter(pk=pk).first()
        if note is None:
            raise SalesNotFound("Sales note not found.")
        note.pinned = False
        note.updated_by_id = self._actor().user_id
        note.save(update_fields=["pinned", "updated_by", "updated_at"])
        return Response(SalesNoteDetailSerializer(note, context={"request": request}).data)