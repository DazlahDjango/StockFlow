from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tenants.api.permissions import CanManageTenant, CanViewTenant
from apps.tenants.api.serializers import DomainCreateSerializer, DomainReadSerializer, DomainVerifySerializer
from apps.tenants.exceptions import DomainNotFound
from apps.tenants.models import TenantDomain
from apps.tenants.services import add_domain, remove_domain, verify_domain
from apps.tenants.services.selectors.domain_selectors import list_domains


class DomainListCreateView(APIView):
    permission_classes = [IsAuthenticated, CanViewTenant]

    def get(self, request):
        queryset = list_domains(request.tenant)
        return Response({"data": DomainReadSerializer(queryset, many=True).data})

    def post(self, request):
        self.permission_classes = [IsAuthenticated, CanManageTenant]
        self.check_permissions(request)
        serializer = DomainCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        domain = add_domain(actor=request.user, tenant=request.tenant, hostname=serializer.validated_data["hostname"], is_primary=serializer.validated_data.get("is_primary", False))
        payload = DomainReadSerializer(domain).data
        payload["verification_token"] = domain.verification_token
        return Response({"data": payload}, status=status.HTTP_201_CREATED)


class DomainVerifyView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def post(self, request, domain_id):
        domain = TenantDomain.objects.for_tenant(request.tenant).filter(pk=domain_id).first()
        if domain is None:
            raise DomainNotFound()
        serializer = DomainVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = verify_domain(actor=request.user, tenant=request.tenant, domain=domain, verification_token=serializer.validated_data["token"])
        return Response({"data": DomainReadSerializer(updated).data})


class DomainDetailView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def delete(self, request, domain_id):
        domain = TenantDomain.objects.for_tenant(request.tenant).filter(pk=domain_id).first()
        if domain is None:
            raise DomainNotFound()
        remove_domain(actor=request.user, tenant=request.tenant, domain=domain)
        return Response(status=status.HTTP_204_NO_CONTENT)