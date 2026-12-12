from rest_framework import status

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.goods_receipt import GoodsReceiptFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.views.base import ProcurementAPIView
from apps.procurement.api.permissions.goods_receipt import (
    CanCancelGoodsReceipt,
    CanCreateGoodsReceipt,
    CanEditGoodsReceipt,
    CanPostGoodsReceipt,
    CanReverseGoodsReceipt,
    CanViewGoodsReceipt,
)
from apps.procurement.api.serializers.goods_receipt import GoodsReceiptListSerializer, GoodsReceiptSerializer
from apps.procurement.api.throttles import ProcurementReadThrottle, ProcurementReceiptThrottle
from apps.procurement.exceptions import GoodsReceiptNotFoundError
from apps.procurement.models import GoodsReceipt
from apps.procurement.services.goods_receipt import (
    cancel_goods_receipt,
    create_goods_receipt,
    get_goods_receipt,
    list_goods_receipts,
    post_goods_receipt,
    reverse_goods_receipt,
    update_goods_receipt,
)


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class GoodsReceiptListView(ProcurementAPIView):
    permission_classes = (CanViewGoodsReceipt, CanCreateGoodsReceipt)
    throttle_classes = (ProcurementReadThrottle, ProcurementReceiptThrottle)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = GoodsReceiptFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        filters = GoodsReceiptFilter(request.query_params, queryset=GoodsReceipt.objects.all()).form.cleaned_data if request.query_params else {}
        qs = list_goods_receipts(actor=actor, tenant=tenant, filters=filters)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = GoodsReceiptListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        serializer = GoodsReceiptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        receipt = create_goods_receipt(actor=actor, tenant=tenant, data=serializer.validated_data, request=request)
        return success_response(data=GoodsReceiptSerializer(receipt).data, status_code=status.HTTP_201_CREATED)


class GoodsReceiptDetailView(ProcurementAPIView):
    permission_classes = (CanViewGoodsReceipt, CanEditGoodsReceipt)
    throttle_classes = (ProcurementReadThrottle, ProcurementReceiptThrottle)

    def get(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = get_goods_receipt(actor=actor, tenant=tenant, receipt_id=receipt_id)
        return success_response(data=GoodsReceiptSerializer(receipt).data)

    def patch(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
        if receipt is None:
            raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
        serializer = GoodsReceiptSerializer(receipt, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        receipt = update_goods_receipt(actor=actor, receipt=receipt, data=serializer.validated_data, request=request)
        return success_response(data=GoodsReceiptSerializer(receipt).data)

    def delete(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
        if receipt is None:
            raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
        from apps.procurement.access.assertions import ProcurementAssertions
        ProcurementAssertions.assert_policy(actor, "procurement.receipt.edit")
        ProcurementAssertions.assert_receipt_mutable(receipt)
        receipt.soft_delete(by=actor.user)
        return success_response(data={"id": str(receipt.pk), "deleted": True})


class GoodsReceiptPostView(ProcurementAPIView):
    permission_classes = (CanPostGoodsReceipt,)
    throttle_classes = (ProcurementReceiptThrottle,)

    def post(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
        if receipt is None:
            raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
        receipt = post_goods_receipt(actor=actor, receipt=receipt, request=request)
        return success_response(data=GoodsReceiptSerializer(receipt).data)


class GoodsReceiptCancelView(ProcurementAPIView):
    permission_classes = (CanCancelGoodsReceipt,)
    throttle_classes = (ProcurementReceiptThrottle,)

    def post(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
        if receipt is None:
            raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
        reason = (request.data or {}).get("reason", "")
        receipt = cancel_goods_receipt(actor=actor, receipt=receipt, reason=reason, request=request)
        return success_response(data=GoodsReceiptSerializer(receipt).data)


class GoodsReceiptReverseView(ProcurementAPIView):
    permission_classes = (CanReverseGoodsReceipt,)
    throttle_classes = (ProcurementReceiptThrottle,)

    def post(self, request, receipt_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
        if receipt is None:
            raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
        reason = (request.data or {}).get("reason", "")
        receipt = reverse_goods_receipt(actor=actor, receipt=receipt, reason=reason, request=request)
        return success_response(data=GoodsReceiptSerializer(receipt).data)