from rest_framework import status

from apps.common.api.responses import success_response
from apps.procurement.access.actor import require_procurement_actor
from apps.procurement.api.filters.sequence import SequenceFilter
from apps.procurement.api.pagination import ProcurementPageNumberPagination
from apps.procurement.api.permissions.base import ProcurementBasePermission
from apps.procurement.api.serializers.sequence import SequenceSerializer
from apps.procurement.api.throttles import ProcurementReadThrottle, ProcurementSequenceThrottle
from apps.procurement.api.views.base import ProcurementAPIView
from apps.procurement.exceptions import SequenceNotFoundError
from apps.procurement.models import Sequence
from apps.procurement.services.sequence import issue_sequence_number, reset_sequence, set_sequence_active


class CanViewSequence(ProcurementBasePermission):
    required_permission = "procurement.sequence.view"
    code = "cannot_view_sequence"
    message = "You do not have permission to view sequences."


class CanConfigureSequence(ProcurementBasePermission):
    required_permission = "procurement.sequence.configure"
    code = "cannot_configure_sequence"
    message = "You do not have permission to configure sequences."


def _resolve_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        from apps.common.exceptions import TenantContextMissing
        raise TenantContextMissing("Tenant context is required.")
    return tenant


class SequenceListView(ProcurementAPIView):
    permission_classes = (CanViewSequence,)
    throttle_classes = (ProcurementReadThrottle,)
    pagination_class = ProcurementPageNumberPagination
    filterset_class = SequenceFilter

    def get(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        qs = Sequence.objects.active().filter(tenant=tenant).current()
        cleaned = SequenceFilter(request.query_params, queryset=qs).form.cleaned_data if request.query_params else {}
        for field, value in cleaned.items():
            if value in (None, "", []):
                continue
            if field == "scope":
                qs = qs.filter(scope__in=value if isinstance(value, (list, tuple)) else [value])
            elif field == "reset_policy":
                qs = qs.filter(reset_policy__in=value if isinstance(value, (list, tuple)) else [value])
            elif field == "prefix":
                qs = qs.filter(prefix__iexact=value)
            elif field == "is_active":
                qs = qs.filter(is_active=value)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = SequenceSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        serializer = SequenceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        scope = data["scope"]
        name = data.get("name") or f"default_{scope}"
        sequence = Sequence.objects.create(
            tenant=tenant,
            scope=scope,
            name=name,
            prefix=data["prefix"],
            padding=data.get("padding", 6),
            step=data.get("step", 1),
            next_value=1,
            reset_policy=data.get("reset_policy", "never"),
            is_active=True,
            metadata=data.get("metadata"),
            created_by=actor.user,
            updated_by=actor.user,
        )
        return success_response(data=SequenceSerializer(sequence).data, status_code=status.HTTP_201_CREATED)


class SequenceDetailView(ProcurementAPIView):
    permission_classes = (CanViewSequence, CanConfigureSequence)
    throttle_classes = (ProcurementReadThrottle, ProcurementSequenceThrottle)

    def get(self, request, sequence_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        sequence = Sequence.objects.active().filter(tenant=tenant, pk=sequence_id).first()
        if sequence is None:
            raise SequenceNotFoundError("Sequence not found.", details={"sequence_id": str(sequence_id)})
        return success_response(data=SequenceSerializer(sequence).data)

    def patch(self, request, sequence_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        sequence = Sequence.objects.active().filter(tenant=tenant, pk=sequence_id).first()
        if sequence is None:
            raise SequenceNotFoundError("Sequence not found.", details={"sequence_id": str(sequence_id)})
        serializer = SequenceSerializer(sequence, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        for field in ("prefix", "padding", "step", "reset_policy", "name"):
            if field in data:
                setattr(sequence, field, data[field])
        sequence.updated_by = actor.user
        sequence.save()
        if "is_active" in data:
            sequence = set_sequence_active(
                actor=actor,
                tenant=tenant,
                sequence=sequence,
                is_active=data["is_active"],
                request=request,
            )
        return success_response(data=SequenceSerializer(sequence).data)

    def delete(self, request, sequence_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        sequence = Sequence.objects.active().filter(tenant=tenant, pk=sequence_id).first()
        if sequence is None:
            raise SequenceNotFoundError("Sequence not found.", details={"sequence_id": str(sequence_id)})
        sequence.soft_delete(by=actor.user)
        return success_response(data={"id": str(sequence.pk), "deleted": True})


class SequenceResetView(ProcurementAPIView):
    permission_classes = (CanConfigureSequence,)
    throttle_classes = (ProcurementSequenceThrottle,)

    def post(self, request, sequence_id):
        actor = require_procurement_actor(request)
        tenant = _resolve_tenant(request)
        sequence = Sequence.objects.active().filter(tenant=tenant, pk=sequence_id).first()
        if sequence is None:
            raise SequenceNotFoundError("Sequence not found.", details={"sequence_id": str(sequence_id)})
        sequence = reset_sequence(actor=actor, tenant=tenant, sequence=sequence, request=request)
        return success_response(data=SequenceSerializer(sequence).data)