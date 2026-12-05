from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.inventory.api.exceptions import inventory_exception_handler
from apps.inventory.api.permissions import HasInventoryPermission
from apps.inventory.services.reconciliation import ReconciliationService

__all__ = ["ReconciliationView"]


class ReconciliationView(APIView):
    permission_classes = (IsAuthenticated, HasInventoryPermission)
    required_inventory_permissions = frozenset({"inventory.reconciliation.run"})

    def get_exception_handler(self):
        return inventory_exception_handler

    def get(self, request, *args, **kwargs):
        tenant = getattr(request, "tenant", None)
        report = ReconciliationService.run(tenant=tenant)
        return Response({"success": True, "data": {"tenant_id": report.tenant_id, "total_balances": report.total_balances, "violations": [{"code": v.code, "balance_id": v.balance_id, "product_id": v.product_id, "warehouse_id": v.warehouse_id, "expected": v.expected, "actual": v.actual, "details": v.details} for v in report.violations], "repairable": report.repairable}})