from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.api.permissions import HasTenantContext, IsMemberOfCurrentTenant, MFANotPending
from apps.accounts.api.serializers.profile import AvatarUploadSerializer, UserProfileSerializer, UserProfileUpdateSerializer
from apps.accounts.api.throttles import AvatarUploadThrottle, ProfileUpdateThrottle
from apps.accounts.exceptions import TenantContextMissingError
from apps.accounts.services.audit.account_audit import AccountAuditService
from apps.accounts.services.profile.avatar import AvatarService
from apps.accounts.services.profile.profile_manager import UserProfileService


class UserProfileView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [ProfileUpdateThrottle]

    def get(self, request, *args, **kwargs):
        profile = UserProfileService.get(user=request.user)
        return Response({"success": True, "data": UserProfileSerializer(profile).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def patch(self, request, *args, **kwargs):
        serializer = UserProfileUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        before = UserProfileSerializer.snapshot(UserProfileService.get(user=request.user))
        profile = UserProfileService.update(user=request.user, data=serializer.validated_data, updated_by=request.user)
        after = UserProfileSerializer.snapshot(profile)
        AccountAuditService.profile_updated(actor=request.user, user=request.user, before=before, after=after, request=request)
        return Response({"success": True, "data": UserProfileSerializer(profile).data}, status=status.HTTP_200_OK)

    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        UserProfileService.delete(user=request.user, deleted_by=request.user)
        AccountAuditService.emit(action="delete", tenant=getattr(request, "tenant", None), actor=request.user, target_type="accounts.userprofile", target_id=str(request.user.id), request=request)
        return Response({"success": True, "data": {"deleted": True}}, status=status.HTTP_200_OK)


class AvatarView(APIView):
    permission_classes = [HasTenantContext, IsMemberOfCurrentTenant, MFANotPending]
    throttle_classes = [AvatarUploadThrottle]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        serializer = AvatarUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AvatarService.upload(user=request.user, uploaded_file=serializer.validated_data["file"], updated_by=request.user)
        AccountAuditService.avatar_updated(actor=request.user, user=request.user, request=request)
        return Response({"success": True, "data": result}, status=status.HTTP_200_OK)

    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        result = AvatarService.remove(user=request.user, updated_by=request.user)
        AccountAuditService.avatar_removed(actor=request.user, user=request.user, request=request)
        return Response({"success": True, "data": result}, status=status.HTTP_200_OK)