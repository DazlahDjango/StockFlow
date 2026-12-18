from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.recovery import RecoveryPlanFilter, RestoreJobFilter, RestoreVerificationFilter
from apps.configs.api.serializers.recovery import DrDrillRequestSerializer, FullRecoveryRequestSerializer, PitrRecoveryRequestSerializer, RecoveryPlanSerializer, RestoreJobSerializer, RestoreVerificationSerializer, TenantRecoveryRequestSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import RecoveryPlanNotFoundError, RecoveryExecutionError
from apps.configs.managers.recovery import RecoveryPlanManager, RestoreJobManager, RestoreVerificationManager
from apps.configs.models import RecoveryPlan, RestoreJob, RestoreVerification
from apps.configs.services import recovery_service


class RecoveryPlanListView(PlatformListAPIView):
    model = RecoveryPlan
    filterset_class = RecoveryPlanFilter
    serializer_class = RecoveryPlanSerializer

    def get_queryset(self):
        return RecoveryPlan.objects.alive().ordered_by_priority()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RecoveryPlanSerializer(items, many=True).data})


class RecoveryPlanCreateView(PlatformAPIView):
    def post(self, request):
        serializer = RecoveryPlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        plan = RecoveryPlanManager().create(**data)
        return envelope(data=RecoveryPlanSerializer(plan).data, status_code=status.HTTP_201_CREATED)


class RecoveryPlanDetailView(PlatformAPIView):
    def get(self, request, plan_id: int):
        plan = RecoveryPlanManager().alive().filter(id=plan_id).first()
        if plan is None:
            raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
        return envelope(data=RecoveryPlanSerializer(plan).data)

    def patch(self, request, plan_id: int):
        serializer = RecoveryPlanSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        manager = RecoveryPlanManager()
        plan = manager.alive().filter(id=plan_id).first()
        if plan is None:
            raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
        payload = dict(serializer.validated_data)
        if payload:
            manager.filter(id=plan_id).update(**payload)
        return envelope(data=RecoveryPlanSerializer(manager.filter(id=plan_id).first()).data)

    def delete(self, request, plan_id: int):
        manager = RecoveryPlanManager()
        plan = manager.alive().filter(id=plan_id).first()
        if plan is None:
            raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
        manager.filter(id=plan_id).update(is_deleted=True, deleted_at=__import__("django.utils.timezone", fromlist=["now"]).now(), is_enabled=False)
        return envelope(data={"deleted": True})


class RecoveryPlanSetDefaultView(PlatformAPIView):
    def post(self, request, plan_id: int):
        manager = RecoveryPlanManager()
        plan = manager.alive().filter(id=plan_id).first()
        if plan is None:
            raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
        manager.set_default(plan_id, mode=plan.mode)
        return envelope(data={"plan_id": plan_id, "is_default": True})


class FullRecoveryRunView(PlatformAPIView):
    def post(self, request):
        serializer = FullRecoveryRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = recovery_service.run_full_recovery(actor=self.get_actor(), source_backup_id=data.get("source_backup_id"), plan_id=data.get("plan_id"), target=data.get("target", "staging"), target_database=data.get("target_database", ""), execute=data.get("execute", True))
        status_code = status.HTTP_202_ACCEPTED if data.get("execute", True) else status.HTTP_200_OK
        return envelope(data=result, status_code=status_code)


class PitrRecoveryRunView(PlatformAPIView):
    def post(self, request):
        serializer = PitrRecoveryRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = recovery_service.run_pitr_recovery(actor=self.get_actor(), target_time=data["target_time"], plan_id=data.get("plan_id"), target=data.get("target", "staging"), target_database=data.get("target_database", ""), execute=data.get("execute", True))
        status_code = status.HTTP_202_ACCEPTED if data.get("execute", True) else status.HTTP_200_OK
        return envelope(data=result, status_code=status_code)


class TenantRecoveryRunView(PlatformAPIView):
    def post(self, request):
        serializer = TenantRecoveryRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = recovery_service.run_tenant_recovery(actor=self.get_actor(), tenant_id=data["tenant_id"], source_backup_id=data["source_backup_id"], plan_id=data.get("plan_id"), target_database=data.get("target_database", ""), execute=data.get("execute", True))
        status_code = status.HTTP_202_ACCEPTED if data.get("execute", True) else status.HTTP_200_OK
        return envelope(data=result, status_code=status_code)


class RestorePromoteView(PlatformAPIView):
    def post(self, request, restore_job_id: int):
        result = recovery_service.promote_staged_restore(restore_job_id=restore_job_id, actor=self.get_actor())
        return envelope(data=result)


class RestoreJobListView(PlatformListAPIView):
    model = RestoreJob
    filterset_class = RestoreJobFilter
    serializer_class = RestoreJobSerializer

    def get_queryset(self):
        return RestoreJob.objects.select_related("plan", "source_backup").order_by("-created_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RestoreJobSerializer(items, many=True).data})


class RestoreJobDetailView(PlatformAPIView):
    def get(self, request, restore_job_id: int):
        return envelope(data=recovery_service.get_restore_job(restore_job_id=restore_job_id))


class RestoreJobVerificationsView(PlatformAPIView):
    def get(self, request, restore_job_id: int):
        return envelope(data=recovery_service.restore_verifications(restore_job_id=restore_job_id))


class RestoreVerificationListView(PlatformListAPIView):
    model = RestoreVerification
    filterset_class = RestoreVerificationFilter
    serializer_class = RestoreVerificationSerializer

    def get_queryset(self):
        return RestoreVerification.objects.select_related("restore_job").order_by("restore_job_id", "sequence", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RestoreVerificationSerializer(items, many=True).data})


class DrDrillRunView(PlatformAPIView):
    def post(self, request):
        serializer = DrDrillRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = recovery_service.schedule_dr_drill(actor=self.get_actor(), plan_id=serializer.validated_data.get("plan_id"))
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)