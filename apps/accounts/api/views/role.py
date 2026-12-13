from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.filters.role import RoleFilter
from apps.accounts.api.pagination import StandardPagination
from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, MFANotPending
from apps.accounts.api.serializers.role import RoleSerializer
from apps.accounts.exceptions import NotFoundError, PermissionNotFoundError, TenantContextMissingError
from apps.accounts.models.permission import Permission
from apps.accounts.models.role import Role
from apps.accounts.services.audit.account_audit import AccountAuditService


class RoleViewSet(GenericViewSet):
    serializer_class = RoleSerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, IsTenantAdmin, MFANotPending]
    filterset_class = RoleFilter
    pagination_class = StandardPagination
    ordering = ("name",)

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return Role.objects.none()
        return Role.objects.for_tenant(tenant).alive().with_permissions()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(RoleSerializer(page, many=True).data)
        return Response({"success": True, "data": RoleSerializer(queryset, many=True).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None, *args, **kwargs):
        role = self.get_queryset().filter(pk=pk).first()
        if role is None:
            raise NotFoundError(message="Role not found.")
        return Response({"success": True, "data": RoleSerializer(role).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = RoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        role = Role.objects.create(tenant=tenant, code=data["code"], name=data["name"], description=data.get("description", ""), user_type=data.get("user_type", "tenant"), is_system=False, is_default=data.get("is_default", False), is_active=data.get("is_active", True), created_by=request.user)
        permission_codes = data.get("permission_codes") or []
        if permission_codes:
            perms = Permission.objects.for_tenant(tenant).by_codes(permission_codes).alive()
            role.permissions.set(perms)
        AccountAuditService.emit(action="create", tenant=tenant, actor=request.user, target_type="accounts.role", target_id=str(role.id), after=RoleSerializer.snapshot(role), request=request)
        return Response({"success": True, "data": RoleSerializer(role).data}, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def update(self, request, pk=None, *args, **kwargs):
        return self._update(request, pk, partial=False)

    @transaction.atomic
    def partial_update(self, request, pk=None, *args, **kwargs):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, partial):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        role = self.get_queryset().filter(pk=pk).first()
        if role is None:
            raise NotFoundError(message="Role not found.")
        if role.is_system:
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="System roles cannot be modified.")
        before = RoleSerializer.snapshot(role)
        serializer = RoleSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        for field in ("code", "name", "description", "user_type", "is_default", "is_active"):
            if field in data:
                setattr(role, field, data[field])
        role.updated_by = request.user
        role.save()
        if "permission_codes" in data:
            perms = Permission.objects.for_tenant(tenant).by_codes(data["permission_codes"] or []).alive()
            role.permissions.set(perms)
        after = RoleSerializer.snapshot(role)
        AccountAuditService.emit(action="update", tenant=tenant, actor=request.user, target_type="accounts.role", target_id=str(role.id), before=before, after=after, request=request)
        return Response({"success": True, "data": RoleSerializer(role).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def destroy(self, request, pk=None, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        role = self.get_queryset().filter(pk=pk).first()
        if role is None:
            raise NotFoundError(message="Role not found.")
        if role.is_system:
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="System roles cannot be deleted.")
        before = RoleSerializer.snapshot(role)
        role.soft_delete(by=request.user)
        AccountAuditService.emit(action="soft_delete", tenant=tenant, actor=request.user, target_type="accounts.role", target_id=str(role.id), before=before, request=request)
        return Response({"success": True, "data": {"deleted": True, "role_id": str(role.id)}}, status=status.HTTP_200_OK)