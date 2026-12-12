from rest_framework import status

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.supplier_order_reference import SupplierOrderReferenceFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.permissions.base import ProcurementBasePermission
from apps.procurement.api.serializers.supplier_order_reference import SupplierOrderReferenceSerializer
from apps.procurement.api.throttles import ProcurementReadThrottle, ProcurementWriteThrottle
from apps.procurement.api.views.base import ProcurementAPIView
from apps.procurement.exceptions import SupplierReferenceNotFoundError
from apps.procurement.models import SupplierOrderReference
from apps.procurement.services.audit import ProcurementAudit


class CanViewSupplierReference(ProcurementBasePermission):
    required_permission = "procurement.order.view"
    code = "cannot_view_supplier_reference"
    message = "You do not have permission to view supplier order references."


class CanManageSupplierReference(ProcurementBasePermission):
    required_permission = "procurement.order.edit"
    code = "cannot_manage_supplier_reference"
    message = "You do not have permission to manage supplier order references."


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class SupplierOrderReferenceListView(ProcurementAPIView):
    permission_classes = (CanViewSupplierReference, CanManageSupplierReference)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = SupplierOrderReferenceFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        filters = SupplierOrderReferenceFilter(request.query_params, queryset=SupplierOrderReference.objects.all()).form.cleaned_data if request.query_params else {}
        qs = SupplierOrderReference.objects.active().filter(tenant=tenant)
        if "status" in filters and filters["status"]:
            status_value = filters["status"]
            qs = qs.filter(status__in=status_value if isinstance(status_value, (list, tuple)) else [status_value])
        if "purchase_order" in filters and filters["purchase_order"]:
            qs = qs.filter(purchase_order_id=filters["purchase_order"])
        if "supplier" in filters and filters["supplier"]:
            qs = qs.filter(supplier_id=filters["supplier"])
        if "reference" in filters and filters["reference"]:
            qs = qs.filter(reference__iexact=filters["reference"])
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = SupplierOrderReferenceSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        serializer = SupplierOrderReferenceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        reference = SupplierOrderReference.objects.create(
            tenant=tenant,
            purchase_order=data["purchase_order"],
            supplier=data["supplier"],
            reference=data["reference"],
            status=data.get("status", "active"),
            notes=data.get("notes", ""),
            metadata=data.get("metadata"),
            created_by=actor.user,
            updated_by=actor.user,
        )
        ProcurementAudit.record_supplier_reference(reference=reference, actor=actor, tenant=tenant, event_code="procurement.supplier_reference_created")
        return success_response(data=SupplierOrderReferenceSerializer(reference).data, status_code=status.HTTP_201_CREATED)


class SupplierOrderReferenceDetailView(ProcurementAPIView):
    permission_classes = (CanViewSupplierReference, CanManageSupplierReference)
    throttle_classes = (ProcurementReadThrottle, ProcurementWriteThrottle)

    def get(self, request, reference_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        reference = SupplierOrderReference.objects.active().filter(tenant=tenant, pk=reference_id).first()
        if reference is None:
            raise SupplierReferenceNotFoundError("Supplier order reference not found.", details={"reference_id": str(reference_id)})
        return success_response(data=SupplierOrderReferenceSerializer(reference).data)

    def patch(self, request, reference_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        reference = SupplierOrderReference.objects.active().filter(tenant=tenant, pk=reference_id).first()
        if reference is None:
            raise SupplierReferenceNotFoundError("Supplier order reference not found.", details={"reference_id": str(reference_id)})
        serializer = SupplierOrderReferenceSerializer(reference, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        for field in ("reference", "status", "notes", "metadata"):
            if field in data:
                setattr(reference, field, data[field])
        reference.updated_by = actor.user
        reference.save()
        ProcurementAudit.record_supplier_reference(reference=reference, actor=actor, tenant=tenant, event_code="procurement.supplier_reference_updated")
        return success_response(data=SupplierOrderReferenceSerializer(reference).data)

    def delete(self, request, reference_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        reference = SupplierOrderReference.objects.active().filter(tenant=tenant, pk=reference_id).first()
        if reference is None:
            raise SupplierReferenceNotFoundError("Supplier order reference not found.", details={"reference_id": str(reference_id)})
        reference.soft_delete(by=actor.user)
        return success_response(data={"id": str(reference.pk), "deleted": True})