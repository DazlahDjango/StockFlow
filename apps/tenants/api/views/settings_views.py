from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tenants.api.permissions import CanManageTenant, CanViewTenant
from apps.tenants.api.serializers import SettingsReadSerializer, SettingsResetSerializer, SettingsUpdateSerializer
from apps.tenants.services import reset_settings, update_settings


class SettingsView(APIView):
    permission_classes = [IsAuthenticated, CanViewTenant]

    def get(self, request):
        return Response({"data": SettingsReadSerializer(request.tenant.settings).data})

    def patch(self, request):
        self.permission_classes = [IsAuthenticated, CanManageTenant]
        self.check_permissions(request)
        serializer = SettingsUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        settings_row = update_settings(actor=request.user, tenant=request.tenant, **serializer.validated_data)
        return Response({"data": SettingsReadSerializer(settings_row).data})


class SettingsResetView(APIView):
    permission_classes = [IsAuthenticated, CanManageTenant]

    def post(self, request):
        serializer = SettingsResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        settings_row = reset_settings(actor=request.user, tenant=request.tenant, fields=serializer.validated_data.get("fields"))
        return Response({"data": SettingsReadSerializer(settings_row).data})