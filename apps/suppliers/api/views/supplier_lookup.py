# apps/suppliers/api/views/supplier_lookup.py

from rest_framework.decorators import action

from apps.suppliers.api.permissions import CanViewSuppliers, IsSupplierTenantMember
from apps.suppliers.api.serializers import SupplierLookupSerializer, SupplierSummarySerializer
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.models import Supplier
from apps.suppliers.services.helpers import coerce_str
from apps.suppliers.services.supplier import (
    lookup_suppliers,
    search_suppliers,
    supplier_summary,
)

__all__ = ["SupplierLookupViewSet"]


class SupplierLookupViewSet(SupplierBaseViewSet):
    queryset = Supplier.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSuppliers)
    lookup_url_kwarg = "supplier_id"

    serializer_class_map = {
        "lookup": SupplierLookupSerializer,
        "search": SupplierLookupSerializer,
        "summary": SupplierSummarySerializer,
    }

    @action(detail=False, methods=["get"], url_path="lookup")
    def lookup(self, request):
        term = coerce_str(request.query_params.get("q")) or None
        limit = int(request.query_params.get("limit", 25) or 25)
        results = self.service_call(lookup_suppliers, term=term, limit=limit)
        return self.success(SupplierLookupSerializer(results, many=True, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        term = coerce_str(request.query_params.get("q"))
        limit = int(request.query_params.get("limit", 25) or 25)
        results = self.service_call(search_suppliers, term=term, limit=limit)
        return self.success(SupplierLookupSerializer(results, many=True, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["get"], url_path="summary")
    def summary(self, request, supplier_id=None):
        payload = self.service_call(supplier_summary, supplier_id=supplier_id)
        return self.success(SupplierSummarySerializer(payload, context=self.get_serializer_context()).data)