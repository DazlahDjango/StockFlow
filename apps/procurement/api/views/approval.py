from rest_framework.views import APIView

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.approval import ApprovalFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.permissions.approval import CanActOnApproval, CanViewApproval
from apps.procurement.api.serializers.approval import ApprovalListSerializer, ApprovalSerializer
from apps.procurement.api.throttles import ProcurementApprovalThrottle, ProcurementReadThrottle
from apps.procurement.exceptions import ApprovalNotFoundError
from apps.procurement.models import Approval
from apps.procurement.services.approval import act_on_approval


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class ApprovalListView(APIView):
    permission_classes = (CanViewApproval,)
    throttle_classes = (ProcurementReadThrottle,)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = ApprovalFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        qs = Approval.objects.active().filter(tenant=tenant).order_by_step()
        cleaned = ApprovalFilter(request.query_params, queryset=qs).form.cleaned_data if request.query_params else {}
        for field, value in cleaned.items():
            if value in (None, "", []):
                continue
            if field == "status":
                qs = qs.filter(status__in=value if isinstance(value, (list, tuple)) else [value])
            elif field == "target_type":
                qs = qs.filter(target_type=value)
            elif field == "target_id":
                qs = qs.filter(target_id=str(value))
            elif field == "assigned_to":
                qs = qs.filter(assigned_to_id=value)
            elif field == "decided_by":
                qs = qs.filter(decided_by_id=value)
            elif field == "required_role":
                qs = qs.filter(required_role=value)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = ApprovalListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class ApprovalDetailView(APIView):
    permission_classes = (CanViewApproval,)
    throttle_classes = (ProcurementReadThrottle,)

    def get(self, request, approval_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        approval = Approval.objects.active().filter(tenant=tenant, pk=approval_id).first()
        if approval is None:
            raise ApprovalNotFoundError("Approval record not found.", details={"approval_id": str(approval_id)})
        return success_response(data=ApprovalSerializer(approval).data)


class ApprovalDecisionView(APIView):
    permission_classes = (CanActOnApproval,)
    throttle_classes = (ProcurementApprovalThrottle,)

    def post(self, request, approval_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        approval = Approval.objects.active().filter(tenant=tenant, pk=approval_id).first()
        if approval is None:
            raise ApprovalNotFoundError("Approval record not found.", details={"approval_id": str(approval_id)})
        payload = request.data or {}
        decision = payload.get("decision", "")
        note = payload.get("note", "")
        approval = act_on_approval(actor=actor, approval=approval, decision=decision, note=note, request=request)
        return success_response(data=ApprovalSerializer(approval).data)