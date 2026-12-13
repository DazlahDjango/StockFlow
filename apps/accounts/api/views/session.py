from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet

from apps.accounts.api.filters.session import SessionFilter
from apps.accounts.api.pagination import CursorResultsPagination
from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, MFANotPending
from apps.accounts.api.serializers.session import SessionSerializer
from apps.accounts.api.throttles import SessionManagementThrottle
from apps.accounts.exceptions import SessionNotFoundError, TenantContextMissingError
from apps.accounts.models.session import Session
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.auth.session import SessionService


class SessionViewSet(GenericViewSet):
    serializer_class = SessionSerializer
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [SessionManagementThrottle]
    filterset_class = SessionFilter
    pagination_class = CursorResultsPagination
    ordering = ("-issued_at",)

    def get_queryset(self):
        tenant = getattr(self.request, "tenant", None)
        if tenant is None:
            return Session.objects.none()
        parent_user_pk = self.kwargs.get("user_pk")
        actor = getattr(self.request, "actor", None)
        if parent_user_pk:
            if actor is None or not (actor.is_tenant_admin or actor.is_platform_admin or actor.is_superuser):
                from apps.accounts.exceptions import PermissionDeniedError
                raise PermissionDeniedError(message="Administrator privileges required for nested user resources.")
            return Session.objects.for_tenant(tenant).by_user_id(parent_user_pk).alive()
        base = Session.objects.for_tenant(tenant).alive()
        if actor is not None and (actor.is_tenant_admin or actor.is_platform_admin or actor.is_superuser):
            return base
        return base.by_user(self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(SessionSerializer(page, many=True, context={"session_id": request.session_id}).data)
        return Response({"success": True, "data": SessionSerializer(queryset, many=True, context={"session_id": request.session_id}).data}, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None, *args, **kwargs):
        session = self.get_queryset().filter(pk=pk).first()
        if session is None:
            raise SessionNotFoundError()
        return Response({"success": True, "data": SessionSerializer(session, context={"session_id": request.session_id}).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def destroy(self, request, pk=None, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        session = self.get_queryset().filter(pk=pk).first()
        if session is None:
            raise SessionNotFoundError()
        SessionService.revoke_session(user=session.user, tenant=tenant, session_id=str(session.id), reason="user_revoked")
        AccountAuditService.session_revoked(actor=request.user, tenant=tenant, session=session, request=request)
        return Response({"success": True, "data": {"revoked": True, "session_id": str(session.id)}}, status=status.HTTP_200_OK)


class RevokeAllSessionsView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [SessionManagementThrottle]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            raise TenantContextMissingError()
        exclude_id = request.data.get("exclude_current", True)
        exclude_session_id = getattr(request, "session_id", None) if exclude_id else None
        count = SessionService.revoke_all(user=request.user, tenant=tenant, exclude_session_id=exclude_session_id, reason="user_revoked")
        return Response({"success": True, "data": {"revoked": count}}, status=status.HTTP_200_OK)