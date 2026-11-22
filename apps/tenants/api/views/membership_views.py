from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tenants.api.permissions import CanChangeRole, CanInviteMember, CanManageMembership, IsTenantMember
from apps.tenants.api.serializers import EmptySerializer, InvitationReadSerializer, MembershipChangeRoleSerializer, MembershipInviteSerializer, MembershipReadSerializer
from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.models import TenantMembership
from apps.tenants.services import change_role, invite_member, reactivate_member, remove_member, suspend_member
from apps.tenants.services.selectors import list_active_members, membership_detail


class MembershipListView(APIView):
    permission_classes = [IsAuthenticated, IsTenantMember]

    def get(self, request):
        queryset = list_active_members(request.tenant)
        return Response({"data": MembershipReadSerializer(queryset, many=True).data})

    def post(self, request):
        self.permission_classes = [IsAuthenticated, CanInviteMember]
        self.check_permissions(request)
        serializer = MembershipInviteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation, raw_token = invite_member(actor=request.user, tenant=request.tenant, email=serializer.validated_data["email"], role=serializer.validated_data["role"])
        payload = InvitationReadSerializer(invitation).data
        payload["token"] = raw_token
        return Response({"data": payload}, status=status.HTTP_201_CREATED)


class MembershipDetailView(APIView):
    permission_classes = [IsAuthenticated, CanManageMembership]

    def get(self, request, membership_id):
        membership = membership_detail(request.tenant, membership_id)
        if membership is None:
            raise MembershipNotFound()
        return Response({"data": MembershipReadSerializer(membership).data})

    def delete(self, request, membership_id):
        membership = TenantMembership.objects.for_tenant(request.tenant).filter(pk=membership_id).first()
        if membership is None:
            raise MembershipNotFound()
        remove_member(actor=request.user, tenant=request.tenant, membership=membership)
        return Response(status=status.HTTP_204_NO_CONTENT)

class MembershipChangeRoleView(APIView):
    permission_classes = [IsAuthenticated, CanChangeRole]

    def patch(self, request, membership_id):
        membership = TenantMembership.objects.for_tenant(request.tenant).filter(pk=membership_id).first()
        if membership is None:
            raise MembershipNotFound()
        self.check_object_permissions(request, membership)
        serializer = MembershipChangeRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = change_role(actor=request.user, tenant=request.tenant, membership=membership, new_role=serializer.validated_data["role"])
        return Response({"data": MembershipReadSerializer(updated).data})


class MembershipSuspendView(APIView):
    permission_classes = [IsAuthenticated, CanManageMembership]

    def post(self, request, membership_id):
        membership = TenantMembership.objects.for_tenant(request.tenant).filter(pk=membership_id).first()
        if membership is None:
            raise MembershipNotFound()
        updated = suspend_member(actor=request.user, tenant=request.tenant, membership=membership)
        return Response({"data": MembershipReadSerializer(updated).data})


class MembershipReactivateView(APIView):
    permission_classes = [IsAuthenticated, CanManageMembership]

    def post(self, request, membership_id):
        membership = TenantMembership.objects.for_tenant(request.tenant).filter(pk=membership_id).first()
        if membership is None:
            raise MembershipNotFound()
        updated = reactivate_member(actor=request.user, tenant=request.tenant, membership=membership)
        return Response({"data": MembershipReadSerializer(updated).data})
