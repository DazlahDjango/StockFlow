from rest_framework import status

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.purchase_order import PurchaseOrderFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.views.base import ProcurementAPIView
from apps.procurement.api.permissions.purchase_order import (
    CanApprovePurchaseOrder,
    CanCancelPurchaseOrder,
    CanClosePurchaseOrder,
    CanCreatePurchaseOrder,
    CanEditPurchaseOrder,
    CanRejectPurchaseOrder,
    CanSubmitPurchaseOrder,
    CanViewPurchaseOrder,
)
from apps.procurement.api.serializers.purchase_order import (
    PurchaseOrderListSerializer,
    PurchaseOrderSerializer,
)
from apps.procurement.api.throttles import ProcurementReadThrottle, ProcurementWriteThrottle
from apps.procurement.exceptions import PurchaseOrderNotFoundError
from apps.procurement.models import PurchaseOrder
from apps.procurement.services.purchase_order import (
    approve_purchase_order,
    cancel_purchase_order,
    close_purchase_order,
    create_purchase_order,
    get_purchase_order,
    list_purchase_orders,
    reject_purchase_order,
    submit_purchase_order,
    update_purchase_order,
)


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class PurchaseOrderListView(ProcurementAPIView):
    permission_classes = (CanViewPurchaseOrder, CanCreatePurchaseOrder)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = PurchaseOrderFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        filters = PurchaseOrderFilter(request.query_params, queryset=PurchaseOrder.objects.all()).form.cleaned_data if request.query_params else {}
        qs = list_purchase_orders(actor=actor, tenant=tenant, filters=filters)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = PurchaseOrderListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        serializer = PurchaseOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = create_purchase_order(actor=actor, tenant=tenant, data=serializer.validated_data, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data, status_code=status.HTTP_201_CREATED)


class PurchaseOrderDetailView(ProcurementAPIView):
    permission_classes = (CanViewPurchaseOrder, CanEditPurchaseOrder)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)

    def get(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = get_purchase_order(actor=actor, tenant=tenant, order_id=order_id)
        return success_response(data=PurchaseOrderSerializer(order).data)

    def patch(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        serializer = PurchaseOrderSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        order = update_purchase_order(actor=actor, purchase_order=order, data=serializer.validated_data, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)

    def delete(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        from apps.procurement.access.assertions import ProcurementAssertions
        ProcurementAssertions.assert_policy(actor, "procurement.order.edit")
        ProcurementAssertions.assert_order_mutable(order)
        order.soft_delete(by=actor.user)
        return success_response(data={"id": str(order.pk), "deleted": True})


class PurchaseOrderSubmitView(ProcurementAPIView):
    permission_classes = (CanSubmitPurchaseOrder,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        order = submit_purchase_order(actor=actor, purchase_order=order, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)


class PurchaseOrderApproveView(ProcurementAPIView):
    permission_classes = (CanApprovePurchaseOrder,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        note = (request.data or {}).get("note", "")
        order = approve_purchase_order(actor=actor, purchase_order=order, note=note, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)


class PurchaseOrderRejectView(ProcurementAPIView):
    permission_classes = (CanRejectPurchaseOrder,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        reason = (request.data or {}).get("reason", "")
        order = reject_purchase_order(actor=actor, purchase_order=order, reason=reason, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)


class PurchaseOrderCancelView(ProcurementAPIView):
    permission_classes = (CanCancelPurchaseOrder,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        reason = (request.data or {}).get("reason", "")
        order = cancel_purchase_order(actor=actor, purchase_order=order, reason=reason, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)


class PurchaseOrderCloseView(ProcurementAPIView):
    permission_classes = (CanClosePurchaseOrder,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, order_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
        if order is None:
            raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
        order = close_purchase_order(actor=actor, purchase_order=order, request=request)
        return success_response(data=PurchaseOrderSerializer(order).data)