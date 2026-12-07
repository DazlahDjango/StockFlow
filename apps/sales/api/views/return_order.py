# apps/sales/api/views/return_order.py

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.return_order import ReturnOrderFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.return_order import (
    CanApproveReturns,
    CanReceiveReturns,
    CanRejectReturns,
    CanRequestReturns,
    CanRestockReturns,
    CanViewReturns,
    CanWriteOffReturns,
)
from apps.sales.api.serializers.return_order import (
    ReturnOrderCreateSerializer,
    ReturnOrderDecisionSerializer,
    ReturnOrderDetailSerializer,
    ReturnOrderListSerializer,
)
from apps.sales.api.serializers.return_order_line import ReturnOrderLineDispositionSerializer
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.selectors.return_order import ReturnOrderSelector
from apps.sales.services.order.order_sequence import OrderSequenceService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["ReturnOrderViewSet"]


class ReturnOrderViewSet(viewsets.GenericViewSet):
    pagination_class = SalesPagination
    filterset_class = ReturnOrderFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewReturns()]
        if self.action in {"create"}:
            return [CanRequestReturns()]
        if self.action in {"approve"}:
            return [CanApproveReturns()]
        if self.action in {"reject"}:
            return [CanRejectReturns()]
        if self.action in {"receive"}:
            return [CanReceiveReturns()]
        if self.action in {"restock"}:
            return [CanRestockReturns()]
        if self.action in {"write_off"}:
            return [CanWriteOffReturns()]
        return [CanViewReturns()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = ReturnOrderSelector.list_returns(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = ReturnOrderListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        serializer = ReturnOrderCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        actor = self._actor()
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        from apps.sales.exceptions import ReturnNotFound, SalesValidationError
        from apps.sales.models import Customer, ReturnOrder, ReturnOrderLine, SalesOrder
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_REQUEST)
        order = SalesOrder.objects.for_tenant(actor.tenant_id).active().filter(pk=serializer.validated_data["order_id"]).first()
        if order is None:
            raise ReturnNotFound("Sales order not found for return.")
        SalesAssertions.assert_order_in_tenant(actor, order)
        dispatch = None
        if serializer.validated_data.get("dispatch_id"):
            from apps.sales.models import Dispatch
            dispatch = Dispatch.objects.for_tenant(actor.tenant_id).active().filter(pk=serializer.validated_data["dispatch_id"]).first()
            if dispatch is None:
                raise SalesValidationError("Dispatch not found for return.")
            SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        customer = None
        if order.customer_id is not None:
            customer = Customer.objects.for_tenant(actor.tenant_id).active().filter(pk=order.customer_id).first()
        return_number = OrderSequenceService.next_return_number(tenant=actor.tenant_id)
        record = ReturnOrder.objects.create(
            tenant_id=actor.tenant_id,
            return_number=return_number,
            order=order,
            dispatch=dispatch,
            customer=customer,
            warehouse_id=serializer.validated_data.get("warehouse_id") or order.warehouse_id,
            status="requested",
            reason=serializer.validated_data["reason"],
            reason_details=serializer.validated_data.get("reason_details", ""),
            requested_at=order.updated_at,
            requested_by_id=actor.user_id,
            notes=serializer.validated_data.get("notes", ""),
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        for line_payload in serializer.validated_data["lines"]:
            ReturnOrderLine.objects.create(
                tenant_id=actor.tenant_id,
                return_order=record,
                order_line_id=line_payload.get("order_line_id"),
                position=0,
                product_id=line_payload.get("product_id"),
                product_variant_id=line_payload.get("product_variant_id"),
                sku=line_payload.get("sku"),
                product_name=line_payload.get("product_name", ""),
                warehouse_id=line_payload.get("warehouse_id") or record.warehouse_id,
                disposition="pending_inspection",
                quantity_returned=line_payload.get("quantity"),
                quantity_processed=0,
                unit_price=line_payload.get("unit_price", 0),
                refund_amount=0,
                restock_fee=line_payload.get("restock_fee", 0),
                notes=line_payload.get("notes", ""),
                metadata=line_payload.get("metadata") or {},
                created_by_id=actor.user_id,
                updated_by_id=actor.user_id,
            )
        SalesAudit.record_return(return_order=record, actor=actor.user_id, event_code="sales.return_requested", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        serializer = ReturnOrderDecisionSerializer(data={"action": "approve", **request.data})
        serializer.is_valid(raise_exception=True)
        from apps.sales.access.assertions import SalesAssertions
        SalesAssertions.assert_return_approvable(record)
        from django.utils import timezone
        record.status = "approved"
        record.approved_at = timezone.now()
        record.approved_by_id = self._actor().user_id
        record.updated_by_id = self._actor().user_id
        record.save(update_fields=["status", "approved_at", "approved_by", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=self._actor().user_id, event_code="sales.return_approved", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        serializer = ReturnOrderDecisionSerializer(data={"action": "reject", **request.data})
        serializer.is_valid(raise_exception=True)
        from apps.sales.access.assertions import SalesAssertions
        SalesAssertions.assert_return_approvable(record)
        from django.utils import timezone
        record.status = "rejected"
        record.rejected_at = timezone.now()
        record.rejected_by_id = self._actor().user_id
        record.rejection_reason = serializer.validated_data["reason"]
        record.updated_by_id = self._actor().user_id
        record.save(update_fields=["status", "rejected_at", "rejected_by", "rejection_reason", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=self._actor().user_id, event_code="sales.return_rejected", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="receive")
    def receive(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        if record.status != "approved":
            from apps.sales.exceptions import ReturnNotMutable
            raise ReturnNotMutable("Only approved returns can be received.")
        from django.utils import timezone
        record.status = "received"
        record.received_at = timezone.now()
        record.updated_by_id = self._actor().user_id
        record.save(update_fields=["status", "received_at", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=self._actor().user_id, event_code="sales.return_received", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="line-disposition")
    def set_line_disposition(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        line_id = request.data.get("line_id")
        if not line_id:
            return Response({"detail": "line_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        line = record.lines.active().filter(pk=line_id).first()
        if line is None:
            return Response({"detail": "Return line not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReturnOrderLineDispositionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        line.disposition = serializer.validated_data["disposition"]
        if serializer.validated_data.get("notes"):
            line.notes = serializer.validated_data["notes"]
        line.updated_by_id = self._actor().user_id
        line.save(update_fields=["disposition", "notes", "updated_by", "updated_at"])
        SalesAudit.record_return_line(return_line=line, actor=self._actor().user_id, event_code="sales.return_received", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="restock")
    def restock(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        if record.status not in {"received", "inspecting"}:
            from apps.sales.exceptions import ReturnNotMutable
            raise ReturnNotMutable("Only received or inspecting returns can be restocked.")
        from apps.sales.services.integration.inventory_issue import InventoryIssueIntegration
        from apps.inventory.constants import MovementType, ReferenceType as InventoryReferenceType
        from apps.inventory.services.posting import MovementRequest, ReceiptService
        from django.utils import timezone
        restockable = record.lines.active().filter(disposition="restock")
        for line in restockable:
            if line.product_id is None or line.warehouse_id is None:
                continue
            try:
                ReceiptService.post(MovementRequest(
                    tenant=record.tenant,
                    product=line.product,
                    warehouse=line.warehouse,
                    movement_type=MovementType.RECEIPT,
                    quantity=line.quantity_returned,
                    reference_type=InventoryReferenceType.SALES_RETURN,
                    reference_id=str(record.pk),
                    reason="sales_return_restock",
                    note=f"Return {record.return_number}",
                    occurred_at=None,
                    idempotency_key=f"sales-return-restock-{record.pk}-{line.pk}",
                    actor=self._actor(),
                    metadata={"return_id": str(record.pk), "return_line_id": str(line.pk)},
                ))
            except Exception as exc:
                from apps.sales.exceptions import InventoryIntegrationError
                raise InventoryIntegrationError("Failed to restock return line.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            line.quantity_processed = line.quantity_returned
            line.restocked_at = timezone.now()
            line.updated_by_id = self._actor().user_id
            line.save(update_fields=["quantity_processed", "restocked_at", "updated_by", "updated_at"])
        if record.quantity_restocked is None:
            record.quantity_restocked = 0
        record.quantity_restocked = sum((line.quantity_processed or 0) for line in restockable)
        record.status = "restocked"
        record.updated_by_id = self._actor().user_id
        record.save(update_fields=["quantity_restocked", "status", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=self._actor().user_id, event_code="sales.return_restocked", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="write-off")
    def write_off(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        if record.status not in {"received", "inspecting"}:
            from apps.sales.exceptions import ReturnNotMutable
            raise ReturnNotMutable("Only received or inspecting returns can be written off.")
        from django.utils import timezone
        write_off_lines = record.lines.active().filter(disposition__in=["scrap", "quarantine", "return_to_supplier", "repair"])
        total = 0
        for line in write_off_lines:
            line.quantity_processed = line.quantity_returned
            line.updated_by_id = self._actor().user_id
            line.save(update_fields=["quantity_processed", "updated_by", "updated_at"])
            total += line.quantity_processed or 0
        record.quantity_written_off = total
        record.status = "written_off"
        record.completed_at = timezone.now()
        record.updated_by_id = self._actor().user_id
        record.save(update_fields=["quantity_written_off", "status", "completed_at", "updated_by", "updated_at"])
        SalesAudit.record_return(return_order=record, actor=self._actor().user_id, event_code="sales.return_written_off", request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)