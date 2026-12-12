from rest_framework import status

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.purchase_request import PurchaseRequestFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.views.base import ProcurementAPIView
from apps.procurement.api.permissions.purchase_request import (
    CanApprovePurchaseRequest,
    CanCancelPurchaseRequest,
    CanConvertPurchaseRequest,
    CanCreatePurchaseRequest,
    CanEditPurchaseRequest,
    CanSubmitPurchaseRequest,
    CanViewPurchaseRequest,
)
from apps.procurement.api.serializers.purchase_request import (
    PurchaseRequestListSerializer,
    PurchaseRequestSerializer,
)
from apps.procurement.api.throttles import ProcurementReadThrottle, ProcurementWriteThrottle
from apps.procurement.exceptions import PurchaseRequestNotFoundError
from apps.procurement.models import PurchaseRequest
from apps.procurement.services.purchase_request import (
    cancel_purchase_request,
    create_purchase_request,
    get_purchase_request,
    list_purchase_requests,
    submit_purchase_request,
    update_purchase_request,
)
from apps.procurement.services.purchase_order.create import create_purchase_order


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class PurchaseRequestListView(ProcurementAPIView):
    permission_classes = (CanViewPurchaseRequest, CanCreatePurchaseRequest)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = PurchaseRequestFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        filters = PurchaseRequestFilter(request.query_params, queryset=PurchaseRequest.objects.all()).form.cleaned_data if request.query_params else {}
        qs = list_purchase_requests(actor=actor, tenant=tenant, filters=filters)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = PurchaseRequestListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        serializer = PurchaseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        purchase_request = create_purchase_request(actor=actor, tenant=tenant, data=serializer.validated_data, request=request)
        return success_response(data=PurchaseRequestSerializer(purchase_request).data, status_code=status.HTTP_201_CREATED)


class PurchaseRequestDetailView(ProcurementAPIView):
    permission_classes = (CanViewPurchaseRequest, CanEditPurchaseRequest)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)

    def get(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        purchase_request = get_purchase_request(actor=actor, tenant=tenant, request_id=request_id)
        return success_response(data=PurchaseRequestSerializer(purchase_request).data)

    def patch(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
        if purchase_request is None:
            raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
        serializer = PurchaseRequestSerializer(purchase_request, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        purchase_request = update_purchase_request(actor=actor, purchase_request=purchase_request, data=serializer.validated_data, request=request)
        return success_response(data=PurchaseRequestSerializer(purchase_request).data)

    def delete(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
        if purchase_request is None:
            raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
        from apps.procurement.access.assertions import ProcurementAssertions
        ProcurementAssertions.assert_policy(actor, "procurement.request.edit")
        ProcurementAssertions.assert_request_mutable(purchase_request)
        purchase_request.soft_delete(by=actor.user)
        return success_response(data={"id": str(purchase_request.pk), "deleted": True})


class PurchaseRequestSubmitView(ProcurementAPIView):
    permission_classes = (CanSubmitPurchaseRequest,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
        if purchase_request is None:
            raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
        purchase_request = submit_purchase_request(actor=actor, purchase_request=purchase_request, request=request)
        return success_response(data=PurchaseRequestSerializer(purchase_request).data)


class PurchaseRequestCancelView(ProcurementAPIView):
    permission_classes = (CanCancelPurchaseRequest,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
        if purchase_request is None:
            raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
        reason = (request.data or {}).get("reason", "")
        purchase_request = cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason=reason, request=request)
        return success_response(data=PurchaseRequestSerializer(purchase_request).data)


class PurchaseRequestConvertView(ProcurementAPIView):
    permission_classes = (CanConvertPurchaseRequest,)
    throttle_classes = (ProcurementWriteThrottle,)

    def post(self, request, request_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        from apps.procurement.access.assertions import ProcurementAssertions
        purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
        if purchase_request is None:
            raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
        ProcurementAssertions.assert_request_convertible(purchase_request)
        payload = dict(request.data or {})
        payload.setdefault("source_request", purchase_request)
        order = create_purchase_order(actor=actor, tenant=tenant, data=payload, request=request)
        return success_response(data={"purchase_order_id": str(order.pk), "reference": order.reference}, status_code=status.HTTP_201_CREATED)