from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.audit import PlatformAuditEventFilter
from apps.configs.api.serializers.audit import AuditChainVerifyRequestSerializer, AuditExportRequestSerializer, PlatformAuditEventSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import PlatformAuditEvent
from apps.configs.services import audit_service


class PlatformAuditEventListView(PlatformListAPIView):
    model = PlatformAuditEvent
    filterset_class = PlatformAuditEventFilter
    serializer_class = PlatformAuditEventSerializer

    def get_queryset(self):
        return PlatformAuditEvent.objects.ordered_newest()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": PlatformAuditEventSerializer(items, many=True).data})


class PlatformAuditEventDetailView(PlatformAPIView):
    def get(self, request, event_id: int):
        return envelope(data=audit_service.get_event(actor=self.get_actor(), event_id=event_id))


class PlatformAuditBySequenceView(PlatformAPIView):
    def get(self, request, sequence: int):
        return envelope(data=audit_service.get_event_by_sequence(actor=self.get_actor(), sequence=sequence))


class PlatformAuditLatestView(PlatformAPIView):
    def get(self, request):
        return envelope(data=audit_service.latest_event(actor=self.get_actor()))


class PlatformAuditByCorrelationView(PlatformAPIView):
    def get(self, request, correlation_id: str):
        return envelope(data={"events": audit_service.events_for_correlation(actor=self.get_actor(), correlation_id=correlation_id)})


class PlatformAuditByTargetView(PlatformAPIView):
    def get(self, request, target_type: str, target_id: str):
        limit = self.get_int_param("limit", 50, minimum=1, maximum=500) or 50
        return envelope(data={"events": audit_service.events_for_target(actor=self.get_actor(), target_type=target_type, target_id=target_id, limit=limit)})


class PlatformAuditByActorView(PlatformAPIView):
    def get(self, request, actor_id: str):
        since = request.query_params.get("since")
        limit = self.get_int_param("limit", 50, minimum=1, maximum=500) or 50
        return envelope(data={"events": audit_service.events_for_actor(actor=self.get_actor(), actor_id=actor_id, since=since, limit=limit)})


class PlatformAuditCriticalView(PlatformAPIView):
    def get(self, request):
        since = request.query_params.get("since")
        limit = self.get_int_param("limit", 50, minimum=1, maximum=500) or 50
        return envelope(data={"events": audit_service.critical_events(actor=self.get_actor(), since=since, limit=limit)})


class PlatformAuditSummaryView(PlatformAPIView):
    def get(self, request):
        since = request.query_params.get("since")
        return envelope(data=audit_service.summary(actor=self.get_actor(), since=since))


class PlatformAuditVerifyChainView(PlatformAPIView):
    def post(self, request):
        serializer = AuditChainVerifyRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if data.get("start_sequence") is not None:
            result = audit_service.verify_partial_chain(actor=self.get_actor(), start_sequence=data["start_sequence"], end_sequence=data["end_sequence"])
        else:
            result = audit_service.verify_full_chain(actor=self.get_actor())
        return envelope(data=result)


class PlatformAuditChainHeadView(PlatformAPIView):
    def get(self, request):
        return envelope(data=audit_service.chain_head(actor=self.get_actor()))


class PlatformAuditSequenceGapsView(PlatformAPIView):
    def get(self, request):
        since_sequence = self.get_int_param("since_sequence", 0, minimum=0) or 0
        return envelope(data={"gaps": audit_service.sequence_gaps(actor=self.get_actor(), since_sequence=since_sequence)})


class PlatformAuditDuplicatesView(PlatformAPIView):
    def get(self, request):
        return envelope(data=audit_service.duplicate_sequence_check(actor=self.get_actor()))


class PlatformAuditExportView(PlatformAPIView):
    def post(self, request):
        serializer = AuditExportRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = audit_service.export_events(actor=self.get_actor(), format=data.get("format", "json"), target_type=data.get("target_type") or None, target_id=data.get("target_id") or None, correlation_id=data.get("correlation_id") or None, action=data.get("action") or None, actor_id=data.get("actor_id") or None, outcome=data.get("outcome") or None, severity=data.get("severity") or None, since=data.get("since"), until=data.get("until"))
        return envelope(data=result)