from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import HasPermission, HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, MFANotPending
from apps.accounts.api.serializers.invitation import InvitationAcceptSerializer, InvitationRevokeSerializer, InvitationSendSerializer, InvitationSerializer
from apps.accounts.api.throttles import InvitationAcceptThrottle
from apps.accounts.exceptions import NotFoundError, TenantContextMissingError
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.registration.invitation import InvitationService


class InvitationSendView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, HasPermission("account.invite"), MFANotPending]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        from apps.accounts.tasks.email.invitations import send_invitation_email
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = InvitationSendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = InvitationService.issue(tenant=tenant, email=data["email"], role_id=data.get("role_id"), invited_by=request.user)
        invitation = result["invitation"]
        AccountAuditService.invitation_sent(actor=request.user, tenant=tenant, invitation=invitation, request=request)
        send_invitation_email.delay(data["email"], result["token"], str(tenant.id), invited_by_id=str(request.user.id), expires_at=invitation.expires_at.isoformat() if invitation.expires_at else None)
        return Response({"success": True, "data": InvitationSerializer(invitation).data}, status=status.HTTP_201_CREATED)


class InvitationAcceptView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [InvitationAcceptThrottle]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = InvitationAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = InvitationService.accept(token=data["token"], email=data["email"], tenant=tenant)
        invitation = result["invitation"]
        from apps.accounts.models.user import User
        user = User.objects.by_email(data["email"]).first()
        if user is None:
            from apps.accounts.exceptions import NotFoundError
            raise NotFoundError(message="No account exists for this invitation. Please register first.")
        InvitationService.mark_accepted(invitation=invitation, user=user)
        AccountAuditService.invitation_accepted(actor=user, tenant=tenant, invitation=invitation, request=request)
        return Response({"success": True, "data": {"accepted": True, "tenant_id": str(tenant.id)}}, status=status.HTTP_200_OK)


class InvitationRevokeView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, HasPermission("account.invite"), MFANotPending]

    @transaction.atomic
    def post(self, request, invitation_id, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        invitation = InvitationService.revoke(tenant=tenant, invitation_id=invitation_id)
        AccountAuditService.invitation_revoked(actor=request.user, tenant=tenant, invitation=invitation, request=request)
        return Response({"success": True, "data": {"revoked": True, "invitation_id": str(invitation_id)}}, status=status.HTTP_200_OK)