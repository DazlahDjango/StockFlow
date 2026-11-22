from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.tenants.api.permissions import CanRevokeInvitation
from apps.tenants.api.serializers import InvitationAcceptSerializer, InvitationDeclineSerializer, InvitationReadSerializer, InvitationRevokeSerializer, MembershipReadSerializer
from apps.tenants.exceptions import InvitationNotFound
from apps.tenants.models import TenantInvitation
from apps.tenants.services import accept_invite, decline_invite, revoke_invite
from apps.tenants.services.selectors.membership_selectors import list_pending_invitations


class InvitationAcceptThrottle(ScopedRateThrottle):
    scope = "invitation_accept"


class InvitationDeclineThrottle(ScopedRateThrottle):
    scope = "invitation_decline"


class InvitationListView(APIView):
    permission_classes = [IsAuthenticated, CanRevokeInvitation]

    def get(self, request):
        queryset = list_pending_invitations(request.tenant)
        return Response({"data": InvitationReadSerializer(queryset, many=True).data})


class InvitationRevokeView(APIView):
    permission_classes = [IsAuthenticated, CanRevokeInvitation]

    def post(self, request):
        serializer = InvitationRevokeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = TenantInvitation.objects.for_tenant(request.tenant).filter(pk=serializer.validated_data["invitation_id"]).first()
        if invitation is None:
            raise InvitationNotFound()
        updated = revoke_invite(actor=request.user, tenant=request.tenant, invitation=invitation)
        return Response({"data": InvitationReadSerializer(updated).data})


class InvitationAcceptView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [InvitationAcceptThrottle]

    def post(self, request):
        serializer = InvitationAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = accept_invite(actor=request.user, raw_token=serializer.validated_data["token"])
        return Response({"data": MembershipReadSerializer(membership).data}, status=status.HTTP_201_CREATED)

class InvitationDeclineView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [InvitationDeclineThrottle]

    def post(self, request):
        serializer = InvitationDeclineSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = decline_invite(actor=request.user, raw_token=serializer.validated_data["token"])
        return Response({"data": InvitationReadSerializer(invitation).data})