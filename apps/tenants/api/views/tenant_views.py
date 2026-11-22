from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tenants.api.permissions import CanManageTenant, CanTransferOwnership, CanViewTenant
from apps.tenants.api.serializers import EmptySerializer, TenantCreateSerializer, TenantReadSerializer, TenantTransferOwnershipSerializer, TenantUpdateSerializer
from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.models import TenantMembership
from apps.tenants.services import activate_tenant, archive_tenant, create_tenant, suspend_tenant, transfer_ownership, update_tenant
from apps.tenants.services.selectors import list_tenants_for_user, tenant_detail


class TenantListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = list_tenants_for_user(request.user)
        return Response({"data": TenantReadSerializer(queryset, many=True).data})

    def post(self, request):
        serializer = TenantCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tenant = create_tenant(actor=request.user, **serializer.validated_data)
        return Response({"data": TenantReadSerializer(tenant).data}, status=status.HTTP_201_CREATED)


class TenantDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), CanManageTenant()]
        return [IsAuthenticated(), CanViewTenant()]

    def get(self, request):
        tenant = tenant_detail(request.tenant)
        return Response({"data": TenantReadSerializer(tenant).data})

    def patch(self, request):
        self.permission_classes = [IsAuthenticated, CanManageTenant]
        self.check_permissions(request)
        serializer = TenantUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tenant = update_tenant(actor=request.user, tenant=request.tenant, **serializer.validated_data)
        return Response({"data": TenantReadSerializer(tenant).data})


class TenantActivateView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def post(self, request):
        tenant = activate_tenant(actor=request.user, tenant=request.tenant)
        return Response({"data": TenantReadSerializer(tenant).data})


class TenantSuspendView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def post(self, request):
        tenant = suspend_tenant(actor=request.user, tenant=request.tenant)
        return Response({"data": TenantReadSerializer(tenant).data})


class TenantArchiveView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def post(self, request):
        tenant = archive_tenant(actor=request.user, tenant=request.tenant)
        return Response({"data": TenantReadSerializer(tenant).data})


class TenantTransferOwnershipView(APIView):
    permission_classes = [IsAuthenticated, CanTransferOwnership]

    def post(self, request):
        serializer = TenantTransferOwnershipSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = TenantMembership.objects.for_tenant(request.tenant).filter(pk=serializer.validated_data["membership_id"]).first()
        if membership is None:
            raise MembershipNotFound()
        tenant = transfer_ownership(actor=request.user, tenant=request.tenant, new_owner_membership=membership)
        return Response({"data": TenantReadSerializer(tenant).data})