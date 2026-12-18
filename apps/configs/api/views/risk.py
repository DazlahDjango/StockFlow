from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.risk import MitigationActionFilter, RiskAssessmentFilter, RiskFilter, RiskSignalFilter
from apps.configs.api.serializers.risk import MitigationActionCreateSerializer, MitigationActionSerializer, RiskAssessmentSerializer, RiskCloseSerializer, RiskCreateSerializer, RiskSerializer, RiskSignalSerializer, RiskUpdateSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import RiskNotFoundError
from apps.configs.managers.risk import MitigationActionManager, RiskAssessmentManager, RiskManager, RiskSignalManager
from apps.configs.models import MitigationAction, Risk, RiskAssessment, RiskSignal
from apps.configs.services import risk_service


class RiskListView(PlatformListAPIView):
    model = Risk
    filterset_class = RiskFilter
    serializer_class = RiskSerializer

    def get_queryset(self):
        return Risk.objects.alive().ordered_by_score()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RiskSerializer(items, many=True).data})


class RiskCreateView(PlatformAPIView):
    def post(self, request):
        serializer = RiskCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = risk_service.create_risk(category=data["category"], title=data["title"], likelihood=data["likelihood"], impact=data["impact"], actor=self.get_actor(), description=data.get("description", ""), owner_id=data.get("owner_id", ""), signal_type=data.get("signal_type", ""), review_at=data.get("review_at"))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class RiskDetailView(PlatformAPIView):
    def get(self, request, risk_id: int):
        risk = RiskManager().alive().filter(id=risk_id).first()
        if risk is None:
            raise RiskNotFoundError(f"Risk {risk_id} not found.")
        return envelope(data=RiskSerializer(risk).data)

    def patch(self, request, risk_id: int):
        serializer = RiskUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        result = risk_service.update_risk(risk_id=risk_id, actor=self.get_actor(), **serializer.validated_data)
        return envelope(data=result)


class RiskMitigateView(PlatformAPIView):
    def post(self, request, risk_id: int):
        result = risk_service.mark_risk_mitigated(risk_id=risk_id, actor=self.get_actor())
        return envelope(data=result)


class RiskCloseView(PlatformAPIView):
    def post(self, request, risk_id: int):
        serializer = RiskCloseSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = risk_service.close_risk(risk_id=risk_id, reason=serializer.validated_data.get("reason", ""), actor=self.get_actor())
        return envelope(data=result)


class RiskStartMitigationView(PlatformAPIView):
    def post(self, request, risk_id: int):
        serializer = MitigationActionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = risk_service.start_mitigation(risk_id=risk_id, title=data["title"], actor=self.get_actor(), owner_id=data.get("owner_id", ""), due_at=data.get("due_at"))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class RiskAssessmentRunView(PlatformAPIView):
    def post(self, request):
        result = risk_service.run_assessment(actor=self.get_actor(), trigger="manual")
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class RiskIngestSignalsView(PlatformAPIView):
    def post(self, request):
        signals = risk_service.ingest_signals(actor=self.get_actor())
        return envelope(data={"signals_raised": len(signals), "signals": signals})


class RiskPostureView(PlatformAPIView):
    def get(self, request):
        return envelope(data=risk_service.risk_posture())


class RiskTrendView(PlatformAPIView):
    def get(self, request):
        since = request.query_params.get("since")
        return envelope(data={"trend": risk_service.risk_trend(since=since) if since else []})


class RiskAutoCloseView(PlatformAPIView):
    def post(self, request):
        closed = risk_service.auto_close_risks(actor=self.get_actor())
        return envelope(data={"closed": closed})


class RiskSignalListView(PlatformListAPIView):
    model = RiskSignal
    filterset_class = RiskSignalFilter
    serializer_class = RiskSignalSerializer

    def get_queryset(self):
        return RiskSignal.objects.select_related("risk").order_by("-raised_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RiskSignalSerializer(items, many=True).data})


class RiskSignalResolveView(PlatformAPIView):
    def post(self, request, signal_id: int):
        result = risk_service.resolve_signal(signal_id=signal_id, actor=self.get_actor())
        return envelope(data=result)


class RiskAssessmentListView(PlatformListAPIView):
    model = RiskAssessment
    filterset_class = RiskAssessmentFilter
    serializer_class = RiskAssessmentSerializer

    def get_queryset(self):
        return RiskAssessment.objects.order_by("-assessed_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RiskAssessmentSerializer(items, many=True).data})


class MitigationActionListView(PlatformListAPIView):
    model = MitigationAction
    filterset_class = MitigationActionFilter
    serializer_class = MitigationActionSerializer

    def get_queryset(self):
        return MitigationAction.objects.select_related("risk").order_by("due_at", "created_at", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": MitigationActionSerializer(items, many=True).data})


class MitigationActionCompleteView(PlatformAPIView):
    def post(self, request, action_id: int):
        outcome = request.data.get("outcome", "") if isinstance(request.data, dict) else ""
        result = risk_service.complete_mitigation(action_id=action_id, actor=self.get_actor(), outcome=outcome)
        return envelope(data=result)