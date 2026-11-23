from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, IsSelf, IsTenantAdmin
from apps.accounts.api.serializers.password import PasswordChangeSerializer, PasswordResetConfirmSerializer, PasswordResetRequestSerializer
from apps.accounts.api.throttles import PasswordChangeThrottle, PasswordResetConfirmThrottle, PasswordResetRequestThrottle
from apps.accounts.exceptions import NotFoundError, TenantContextMissingError
from apps.accounts.models.user import User
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.jwt import JWTService
from apps.accounts.services.auth.password import PasswordService
from apps.accounts.services.auth.session import SessionService


class PasswordChangeView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant]
    throttle_classes = [PasswordChangeThrottle]

    @transaction.atomic
    def post(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        PasswordService.change_password(user=request.user, current_password=data["current_password"], new_password=data["new_password"], tenant=tenant)
        SessionService.revoke_all(user=request.user, tenant=tenant, exclude_session_id=getattr(request, "session_id", None), reason="password_changed")
        JWTService.revoke_all_user_sessions(user=request.user, tenant=tenant)
        AccountAuditService.password_changed(actor=request.user, user=request.user, request=request)
        return Response({"success": True, "data": {"changed": True}}, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetRequestThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        from apps.accounts.tasks.email.password_reset import send_password_reset_email
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = PasswordService.request_reset(email=serializer.validated_data["email"], ip_address=getattr(request, "client_ip", ""), user_agent=getattr(request, "client_user_agent", ""))
        AccountAuditService.password_reset_requested(email=serializer.validated_data["email"], request=request)
        if result.get("token") and result.get("user") is not None:
            reset = result.get("reset") or None
            if reset is None:
                from apps.accounts.models.password_reset import PasswordReset
                reset = PasswordReset.objects.by_user(result["user"]).pending().newest_first().first()
            if reset is not None:
                send_password_reset_email.delay(str(result["user"].id), str(reset.id), result["token"])
        return Response({"success": True, "data": {"requested": True}}, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetConfirmThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        from apps.accounts.constants import SessionStatus
        from apps.accounts.models.session import Session
        from django.utils import timezone
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = PasswordService.confirm_reset(token=serializer.validated_data["token"], new_password=serializer.validated_data["new_password"], ip_address=getattr(request, "client_ip", ""), user_agent=getattr(request, "client_user_agent", ""))
        user = result["user"]
        Session.all_objects.filter(user=user, status=SessionStatus.ACTIVE).update(status=SessionStatus.REVOKED, revoke_reason="password_changed", revoked_at=timezone.now(), updated_at=timezone.now())
        AccountAuditService.password_reset_confirmed(actor=user, user=user, request=request)
        return Response({"success": True, "data": {"reset": True, "user_id": str(user.id)}}, status=status.HTTP_200_OK)


class AdminPasswordResetView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin]

    @transaction.atomic
    def post(self, request, user_id):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        user = User.objects.for_tenant(tenant).filter(pk=user_id).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        new_password = request.data.get("new_password", "")
        from apps.accounts.api.serializers.password import PasswordChangeSerializer
        if not new_password:
            from apps.accounts.exceptions import ValidationError
            raise ValidationError(message="new_password is required.", code="missing_password")
        PasswordService.set_password(user=user, new_password=new_password, changed_by=request.user, reason="admin_reset")
        SessionService.revoke_all(user=user, tenant=tenant, reason="password_changed")
        JWTService.revoke_all_user_sessions(user=user, tenant=tenant)
        AccountAuditService.password_changed(actor=request.user, user=user, request=request)
        return Response({"success": True, "data": {"changed": True}}, status=status.HTTP_200_OK)