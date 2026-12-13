from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.filters.user import UserFilter
from apps.accounts.api.pagination import StandardPagination
from apps.accounts.api.permissions import HasAnyPermission, HasTenantContext, IsMemberOfCurrentTenant, IsSelfOrAdmin, IsTenantAdmin, MFANotPending
from apps.accounts.api.serializers.user import UserSerializer, UserUpdateSerializer
from apps.accounts.exceptions import NotFoundError, TenantContextMissingError
from apps.accounts.models.user import User
from apps.accounts.services.audit.account_audit import AccountAuditService


class MeView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]

    def get(self, request, *args, **kwargs):
        return Response({"success": True, "data": UserSerializer(request.user, context={"actor": request.actor}).data}, status=status.HTTP_200_OK)


class UserViewSet(GenericViewSet):
    serializer_class = UserSerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    filterset_class = UserFilter
    pagination_class = StandardPagination
    ordering = ("-created_at",)

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return User.objects.none()
        return User.objects.for_tenant(tenant)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(UserSerializer(page, many=True, context={"actor": request.actor}).data)
        return Response({"success": True, "data": UserSerializer(queryset, many=True, context={"actor": request.actor}).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None, *args, **kwargs):
        actor = request.actor
        if actor and not (actor.is_tenant_admin or actor.is_platform_admin) and str(actor.user_id) != str(pk):
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="You may only retrieve your own account.")
        user = self.get_queryset().filter(pk=pk).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        return Response({"success": True, "data": UserSerializer(user, context={"actor": actor}).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def update(self, request, pk=None, *args, **kwargs):
        return self._update(request, pk, partial=False)

    @transaction.atomic
    def partial_update(self, request, pk=None, *args, **kwargs):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, partial):
        actor = request.actor
        user = self.get_queryset().filter(pk=pk).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        if actor and not (actor.is_tenant_admin or actor.is_platform_admin) and str(actor.user_id) != str(user.id):
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="You may only update your own account.")
        serializer = UserUpdateSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        before = UserSerializer.snapshot(user)
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        user.updated_by = request.user
        user.save()
        after = UserSerializer.snapshot(user)
        AccountAuditService.emit(action="update", tenant=getattr(request, "tenant", None), actor=request.user, target_type="accounts.user", target_id=str(user.id), before=before, after=after, request=request)
        return Response({"success": True, "data": UserSerializer(user, context={"actor": actor}).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def destroy(self, request, pk=None, *args, **kwargs):
        actor = request.actor
        if not (actor and (actor.is_tenant_admin or actor.is_platform_admin)):
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="Administrator privileges required to delete users.")
        user = self.get_queryset().filter(pk=pk).first()
        if user is None:
            raise NotFoundError(message="User not found.")
        if str(user.id) == str(actor.user_id):
            from apps.accounts.exceptions import PermissionDeniedError
            raise PermissionDeniedError(message="You cannot delete your own account.")
        before = UserSerializer.snapshot(user)
        user.soft_delete(by=request.user)
        AccountAuditService.emit(action="user_deleted", tenant=getattr(request, "tenant", None), actor=request.user, target_type="accounts.user", target_id=str(user.id), before=before, request=request)
        return Response({"success": True, "data": {"deleted": True, "user_id": str(user.id)}}, status=status.HTTP_200_OK)