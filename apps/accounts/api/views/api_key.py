from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.filters.api_key import APIKeyFilter
from apps.accounts.api.pagination import StandardPagination
from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, MFANotPending, IsSelf
from apps.accounts.api.serializers.api_key import APIKeyCreateResponseSerializer, APIKeyCreateSerializer, APIKeySerializer
from apps.accounts.api.throttles import APIKeyManagementThrottle
from apps.accounts.exceptions import APIKeyNotFoundError, TenantContextMissingError
from apps.accounts.models.api_key import APIKey
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.api_key import APIKeyService


class APIKeyViewSet(GenericViewSet):
    serializer_class = APIKeySerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [APIKeyManagementThrottle]
    filterset_class = APIKeyFilter
    pagination_class = StandardPagination
    ordering = ("-created_at",)

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return APIKey.objects.none()
        parent_user_pk = self.kwargs.get("user_pk")
        if parent_user_pk:
            from apps.accounts.models.user import User
            actor = getattr(self.request, "actor", None)
            if actor is None or not (actor.is_tenant_admin or actor.is_platform_admin):
                from apps.accounts.exceptions import PermissionDeniedError
                raise PermissionDeniedError(message="Administrator privileges required for nested access.")
            return APIKey.objects.for_tenant(tenant).by_user_id(parent_user_pk).alive()
        base = APIKey.objects.for_tenant(tenant).alive()
        actor = getattr(self.request, "actor", None)
        if actor is not None and (actor.is_tenant_admin or actor.is_platform_admin):
            return base
        return base.by_user(self.request.user)

    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(APIKeySerializer(page, many=True).data)
        return Response({"success": True, "data": APIKeySerializer(queryset, many=True).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None):
        key = self.get_queryset().filter(pk=pk).first()
        if key is None:
            raise APIKeyNotFoundError()
        return Response({"success": True, "data": APIKeySerializer(key).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def create(self, request):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        serializer = APIKeyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = APIKeyService.create_key(user=request.user, tenant=tenant, name=data["name"], scopes=data.get("scopes") or [], expires_at=data.get("expires_at"))
        key = APIKey.objects.for_tenant(tenant).filter(pk=result["key_id"]).first()
        AccountAuditService.api_key_created(actor=request.user, tenant=tenant, api_key=key, request=request)
        return Response({"success": True, "data": APIKeyCreateResponseSerializer({**result, "name": data["name"], "scopes": data.get("scopes") or []}).data}, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def destroy(self, request, pk=None):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        key = self.get_queryset().filter(pk=pk).first()
        if key is None:
            raise APIKeyNotFoundError()
        APIKeyService.revoke_key(user=request.user, tenant=tenant, key_id=str(key.id))
        AccountAuditService.api_key_revoked(actor=request.user, tenant=tenant, api_key=key, request=request)
        return Response({"success": True, "data": {"revoked": True, "key_id": str(key.id)}}, status=status.HTTP_200_OK)