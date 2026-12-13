from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.filters.permission import PermissionFilter
from apps.accounts.api.pagination import StandardPagination
from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, MFANotPending
from apps.accounts.api.serializers.permission import PermissionSerializer
from apps.accounts.exceptions import NotFoundError
from apps.accounts.models.permission import Permission


class PermissionViewSet(GenericViewSet):
    serializer_class = PermissionSerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, MFANotPending]
    filterset_class = PermissionFilter
    pagination_class = StandardPagination
    ordering = ("resource", "action")

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return Permission.objects.none()
        return Permission.objects.for_tenant(tenant).alive()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(PermissionSerializer(page, many=True).data)
        return Response({"success": True, "data": PermissionSerializer(queryset, many=True).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None, *args, **kwargs):
        permission = self.get_queryset().filter(pk=pk).first()
        if permission is None:
            raise NotFoundError(message="Permission not found.")
        return Response({"success": True, "data": PermissionSerializer(permission).data}, status=status.HTTP_200_OK)