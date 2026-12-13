from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, MFANotPending
from apps.accounts.api.serializers.preferences import UserPreferencesSerializer, UserPreferencesUpdateSerializer
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.profile.preferences import UserPreferencesService


class UserPreferencesView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]

    def get(self, request, *args, **kwargs):
        prefs = UserPreferencesService.get(user=request.user)
        return Response({"success": True, "data": UserPreferencesSerializer(prefs).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def patch(self, request, *args, **kwargs):
        serializer = UserPreferencesUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        before = UserPreferencesSerializer.snapshot(UserPreferencesService.get(user=request.user))
        prefs = UserPreferencesService.update(user=request.user, data=serializer.validated_data, updated_by=request.user)
        after = UserPreferencesSerializer.snapshot(prefs)
        AccountAuditService.preferences_updated(actor=request.user, user=request.user, before=before, after=after, request=request)
        return Response({"success": True, "data": UserPreferencesSerializer(prefs).data}, status=status.HTTP_200_OK)


class ResetPreferencesView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        before = UserPreferencesSerializer.snapshot(UserPreferencesService.get(user=request.user))
        prefs = UserPreferencesService.reset_to_defaults(user=request.user)
        after = UserPreferencesSerializer.snapshot(prefs)
        AccountAuditService.preferences_updated(actor=request.user, user=request.user, before=before, after=after, request=request)
        return Response({"success": True, "data": UserPreferencesSerializer(prefs).data}, status=status.HTTP_200_OK)