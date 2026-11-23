from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, MFANotPending
from apps.accounts.api.serializers.mfa import MFABackupCodesSerializer, MFADeviceSerializer, MFADisableSerializer, MFAEnableConfirmSerializer, MFAEnableStartSerializer
from apps.accounts.api.throttles import MFAManagementThrottle
from apps.accounts.exceptions import MFANotEnabledError, TenantContextMissingError
from apps.accounts.models.mfa import MFADevice
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.mfa import MFAService


class MFADeviceViewSet(GenericViewSet):
    serializer_class = MFADeviceSerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [MFAManagementThrottle]
    lookup_field = "pk"

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return MFADevice.objects.none()
        parent_user_pk = self.kwargs.get("user_pk")
        if parent_user_pk:
            from apps.accounts.models.user import User
            actor = getattr(self.request, "actor", None)
            if actor is None or not (actor.is_tenant_admin or actor.is_platform_admin):
                from apps.accounts.exceptions import PermissionDeniedError
                raise PermissionDeniedError(message="Administrator privileges required for nested access.")
            return MFADevice.objects.for_tenant(tenant).by_user_id(parent_user_pk).alive()
        base = MFADevice.objects.for_tenant(tenant).alive()
        actor = getattr(self.request, "actor", None)
        if actor is not None and (actor.is_tenant_admin or actor.is_platform_admin):
            return base
        return base.by_user(self.request.user)

    def list(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        devices = MFAService.list_devices(user=request.user, tenant=tenant)
        return Response({"success": True, "data": MFADeviceSerializer(devices, many=True).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        device = MFADevice.objects.for_tenant(tenant).by_user(request.user).filter(pk=pk).first()
        if device is None:
            from apps.accounts.exceptions import MFADeviceNotFoundError
            raise MFADeviceNotFoundError()
        return Response({"success": True, "data": MFADeviceSerializer(device).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def destroy(self, request, pk=None):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        result = MFAService.remove_device(user=request.user, tenant=tenant, device_id=pk)
        AccountAuditService.emit(action="mfa_device_removed", tenant=tenant, actor=request.user, target_type="accounts.mfadevice", target_id=str(pk), metadata={"mfa_enabled": result.get("mfa_enabled")}, request=request)
        return Response({"success": True, "data": result}, status=status.HTTP_200_OK)


class MFAEnrollView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [MFAManagementThrottle]

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = MFAEnableStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = MFAService.enroll_totp(user=request.user, tenant=tenant, name=serializer.validated_data.get("name", "Authenticator"))
        AccountAuditService.emit(action="mfa_enrolled", tenant=tenant, actor=request.user, target_type="accounts.mfadevice", target_id=result["device_id"], request=request)
        return Response({"success": True, "data": result}, status=status.HTTP_201_CREATED)


class MFAConfirmView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [MFAManagementThrottle]

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = MFAEnableConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = MFAService.confirm_totp(user=request.user, tenant=tenant, device_id=data["device_id"], code=data["code"])
        device = MFADevice.objects.for_tenant(tenant).by_user(request.user).filter(pk=data["device_id"]).first()
        AccountAuditService.mfa_enabled(actor=request.user, tenant=tenant, device=device, request=request)
        return Response({"success": True, "data": {"device_id": result["device_id"], "backup_codes": result["backup_codes"]}}, status=status.HTTP_200_OK)


class MFADisableView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [MFAManagementThrottle]

    @transaction.atomic
    def post(self, request):
        from django.contrib.auth.hashers import check_password
        from apps.accounts.exceptions import CurrentPasswordIncorrectError
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = MFADisableSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not check_password(serializer.validated_data["password"], request.user.password):
            raise CurrentPasswordIncorrectError()
        result = MFAService.disable(user=request.user, tenant=tenant)
        AccountAuditService.mfa_disabled(actor=request.user, tenant=tenant, request=request)
        return Response({"success": True, "data": result}, status=status.HTTP_200_OK)


class MFARegenerateBackupCodesView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [MFAManagementThrottle]

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        result = MFAService.regenerate_backup_codes(user=request.user, tenant=tenant)
        AccountAuditService.emit(action="mfa_backup_codes_regenerated", tenant=tenant, actor=request.user, target_type="accounts.mfadevice", target_id=result["device_id"], request=request)
        return Response({"success": True, "data": {"backup_codes": result["backup_codes"], "device_id": result["device_id"]}}, status=status.HTTP_200_OK)