from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin
from apps.accounts.api.serializers.email_verification import EmailVerificationResendSerializer
from apps.accounts.api.serializers.user import UserCreateSerializer, UserSerializer
from apps.accounts.api.throttles import EmailVerificationResendThrottle, RegistrationThrottle
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.registration.email_verification import EmailVerificationService
from apps.accounts.services.registration.user_registration import UserRegistrationService


class RegisterView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [RegistrationThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = UserRegistrationService.register(
            email=data["email"],
            username=data["username"],
            password=data["password"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            phone_number=data.get("phone_number", ""),
            user_type=data.get("user_type", "tenant"),
            ip_address=getattr(request, "client_ip", ""),
            user_agent=getattr(request, "client_user_agent", ""),
        )
        user = result["user"]
        AccountAuditService.user_registered(user=user, request=request)
        AccountAuditService.email_verification_sent(actor=user, user=user, request=request)
        return Response({"success": True, "data": {"user": UserSerializer(user, context={"actor": None}).data, "requires_email_verification": True}}, status=status.HTTP_201_CREATED)


class ResendVerificationView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [EmailVerificationResendThrottle]
    authentication_classes = []

    @transaction.atomic
    def post(self, request):
        serializer = EmailVerificationResendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = UserRegistrationService.resend_verification(
            email=serializer.validated_data["email"],
            ip_address=getattr(request, "client_ip", ""),
            user_agent=getattr(request, "client_user_agent", ""),
        )
        return Response({"success": True, "data": {"sent": result.get("sent", False)}}, status=status.HTTP_200_OK)


class ActivateUserView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin]

    @transaction.atomic
    def post(self, request, user_id, *args, **kwargs):
        from apps.accounts.exceptions import NotFoundError, TenantContextMissingError
        from apps.accounts.models.user import User
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        user = User.objects.for_tenant(tenant).filter(pk=user_id).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        previous = UserSerializer.snapshot(user)
        from apps.accounts.constants import UserStatus
        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.save(update_fields=["status", "is_active", "updated_at"])
        AccountAuditService.emit(action="user_activated", tenant=tenant, actor=request.user, target_type="accounts.user", target_id=str(user.id), before=previous, after=UserSerializer.snapshot(user), request=request)
        return Response({"success": True, "data": UserSerializer(user, context={"actor": request.actor}).data}, status=status.HTTP_200_OK)


class DeactivateUserView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin]

    @transaction.atomic
    def post(self, request, user_id, *args, **kwargs):
        from django.utils import timezone
        from apps.accounts.constants import SessionRevokeReason, SessionStatus, UserStatus
        from apps.accounts.exceptions import NotFoundError, TenantContextMissingError
        from apps.accounts.models.session import Session
        from apps.accounts.models.user import User
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        user = User.objects.for_tenant(tenant).filter(pk=user_id).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        previous = UserSerializer.snapshot(user)
        user.status = UserStatus.INACTIVE
        user.is_active = False
        user.save(update_fields=["status", "is_active", "updated_at"])
        Session.all_objects.filter(user=user, status=SessionStatus.ACTIVE).update(status=SessionStatus.REVOKED, revoke_reason=SessionRevokeReason.ADMIN_REVOKED, revoked_at=timezone.now(), updated_at=timezone.now())
        AccountAuditService.emit(action="user_deactivated", tenant=tenant, actor=request.user, target_type="accounts.user", target_id=str(user.id), before=previous, after=UserSerializer.snapshot(user), request=request)
        return Response({"success": True, "data": UserSerializer(user, context={"actor": request.actor}).data}, status=status.HTTP_200_OK)