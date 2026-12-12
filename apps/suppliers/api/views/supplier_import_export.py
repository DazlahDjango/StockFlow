# apps/suppliers/api/views/supplier_import_export.py

from rest_framework.decorators import action

from apps.suppliers.api.permissions import CanExportSuppliers, CanImportSuppliers, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierExportRequestSerializer,
    SupplierImportRequestSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.api.throttles import SupplierExportRateThrottle, SupplierImportRateThrottle
from apps.suppliers.services.import_export import (
    export_suppliers_csv,
    export_suppliers_json,
    import_suppliers_csv,
    import_suppliers_json,
)

__all__ = ["SupplierImportExportViewSet"]


class SupplierImportExportViewSet(SupplierBaseViewSet):
    permission_classes = (IsSupplierTenantMember)

    serializer_class_map = {
        "export": SupplierExportRequestSerializer,
        "import_data": SupplierImportRequestSerializer,
    }

    def get_permissions(self):
        if self.action == "export":
            return (IsSupplierTenantMember(), CanExportSuppliers())
        if self.action == "import_data":
            return (IsSupplierTenantMember(), CanImportSuppliers())
        return (IsSupplierTenantMember(),)

    def get_throttles(self):
        if self.action == "export":
            return [SupplierExportRateThrottle()]
        if self.action == "import_data":
            return [SupplierImportRateThrottle()]
        return super().get_throttles()

    @action(detail=False, methods=["post"], url_path="export")
    def export(self, request):
        serializer = SupplierExportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        fmt = serializer.validated_data.get("format", "csv")
        fields = serializer.validated_data.get("fields")
        if fmt == "csv":
            result = self.service_call(export_suppliers_csv, fields=fields)
        else:
            result = self.service_call(export_suppliers_json, fields=fields)
        return self.success({"format": fmt, "row_count": result["row_count"], "content": result["content"]})

    @action(detail=False, methods=["post"], url_path="import")
    def import_data(self, request):
        serializer = SupplierImportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        fmt = serializer.validated_data.get("format", "csv")
        content = serializer.validated_data.get("content")
        file_obj = serializer.validated_data.get("file")
        if file_obj is not None and content is None:
            try:
                content = file_obj.read().decode("utf-8")
            except UnicodeDecodeError:
                return self.success({"error": "decode_failed"}, status_code=400)
        if fmt == "csv":
            result = self.service_call(import_suppliers_csv, content=content)
        else:
            result = self.service_call(import_suppliers_json, content=content)
        return self.success(result)