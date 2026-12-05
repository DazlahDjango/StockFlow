from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.accounts.access.actor import ActorResolver
from apps.inventory.api.exceptions import inventory_exception_handler
from apps.inventory.api.serializers import BalanceExplanationSerializer, MovementHistoryEntrySerializer
from apps.inventory.services.queries import MovementHistory, StockLookup

__all__ = ["StockLookupView", "MovementHistoryView", "BalanceExplanationView"]


class StockLookupView(APIView):
    permission_classes = (IsAuthenticated,)

    def get_exception_handler(self):
        return inventory_exception_handler

    def get(self, request, *args, **kwargs):
        actor = ActorResolver.resolve(request)
        tenant = getattr(request, "tenant", None)
        product = request.query_params.get("product")
        warehouse = request.query_params.get("warehouse")
        if product is None:
            return self._error("product is required", 400)
        data = {
            "product_id": str(product),
            "warehouse_id": str(warehouse) if warehouse else "",
            "on_hand": str(StockLookup.on_hand(tenant, product, warehouse)),
            "reserved": str(StockLookup.reserved(tenant, product, warehouse)),
            "available": str(StockLookup.available(tenant, product, warehouse)),
        }
        return self._success(data)

    def _success(self, data):
        from rest_framework.response import Response
        return Response({"success": True, "data": data})

    def _error(self, message, status_code):
        from rest_framework.response import Response
        return Response({"success": False, "error": {"code": "invalid_request", "message": message, "details": {}}, "status_code": status_code}, status=status_code)


class MovementHistoryView(APIView):
    permission_classes = (IsAuthenticated,)

    def get_exception_handler(self):
        return inventory_exception_handler

    def get(self, request, *args, **kwargs):
        from rest_framework.response import Response
        tenant = getattr(request, "tenant", None)
        product = request.query_params.get("product")
        warehouse = request.query_params.get("warehouse")
        start = request.query_params.get("start")
        end = request.query_params.get("end")
        if product is None:
            return Response({"success": False, "error": {"code": "invalid_request", "message": "product is required", "details": {}}, "status_code": 400}, status=400)
        entries = MovementHistory.entries_for_product(tenant, product, warehouse=warehouse, start=start, end=end)
        data = [{"movement_id": e.movement_id, "movement_type": e.movement_type, "direction": e.direction, "quantity": e.quantity, "reference_type": e.reference_type, "reference_id": e.reference_id, "occurred_at": e.occurred_at, "reason_id": e.reason_id, "note": e.note} for e in entries]
        return Response({"success": True, "data": data})


class BalanceExplanationView(APIView):
    permission_classes = (IsAuthenticated,)

    def get_exception_handler(self):
        return inventory_exception_handler

    def get(self, request, *args, **kwargs):
        from rest_framework.response import Response
        tenant = getattr(request, "tenant", None)
        product = request.query_params.get("product")
        warehouse = request.query_params.get("warehouse")
        if product is None or warehouse is None:
            return Response({"success": False, "error": {"code": "invalid_request", "message": "product and warehouse are required", "details": {}}, "status_code": 400}, status=400)
        data = MovementHistory.balance_explanation(tenant, product, warehouse)
        return Response({"success": True, "data": data})