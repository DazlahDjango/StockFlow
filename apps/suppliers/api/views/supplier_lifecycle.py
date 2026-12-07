# apps/suppliers/api/views/supplier_lifecycle.py

from rest_framework.decorators import action
from rest_framework.response import Response

from apps.suppliers.api.permissions import CanUpdateSupplier, IsSupplierTenantMember
from apps.suppliers.api.serializers import SupplierDetailSerializer, SupplierStatusUpdateSerializer
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.services.supplier import get_supplier, update_supplier_status
from apps.suppliers.services.lifecycle import (
    activate_supplier,
    archive_supplier,
    block_supplier,
    deactivate_supplier,
    restore_supplier,
    unblock_supplier,
)

__all__ = ["SupplierLifecycleViewSet"]


class SupplierLifecycleViewSet(SupplierBaseViewSet):
    permission_classes = (IsSupplierTenantMember, CanUpdateSupplier)
    lookup_url_kwarg = "supplier_id"

    def get_supplier(self, supplier_id):
        return self.service_call(get_supplier, supplier_id=supplier_id)

    def _respond(self, supplier):
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, supplier_id=None):
        return self._respond(self.service_call(activate_supplier, supplier=self.get_supplier(supplier_id)))

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, supplier_id=None):
        return self._respond(self.service_call(deactivate_supplier, supplier=self.get_supplier(supplier_id)))

    @action(detail=True, methods=["post"], url_path="block")
    def block(self, request, supplier_id=None):
        serializer = SupplierStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reason = serializer.validated_data.get("reason") or ""
        return self._respond(self.service_call(block_supplier, supplier=self.get_supplier(supplier_id), reason=reason))

    @action(detail=True, methods=["post"], url_path="unblock")
    def unblock(self, request, supplier_id=None):
        return self._respond(self.service_call(unblock_supplier, supplier=self.get_supplier(supplier_id)))

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, supplier_id=None):
        return self._respond(self.service_call(archive_supplier, supplier=self.get_supplier(supplier_id)))

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None):
        return self._respond(self.service_call(restore_supplier, supplier=self.get_supplier(supplier_id)))

    @action(detail=True, methods=["post"], url_path="status")
    def change_status(self, request, supplier_id=None):
        serializer = SupplierStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            update_supplier_status,
            supplier=self.get_supplier(supplier_id),
            target_status=serializer.validated_data["status"],
        )
        return self._respond(supplier)