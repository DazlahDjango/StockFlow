# apps/reporting/api/serializers/dashboard.py
from rest_framework import serializers

from apps.reporting.api.serializers.inventory_overview import InventoryOverviewSerializer
from apps.reporting.api.serializers.kpi import KpiSerializer
from apps.reporting.api.serializers.low_stock import LowStockSerializer
from apps.reporting.api.serializers.purchase_order_summary import PurchaseOrderSummarySerializer
from apps.reporting.api.serializers.recent_activity import RecentActivitySerializer
from apps.reporting.api.serializers.stock_by_category import StockByCategorySerializer
from apps.reporting.api.serializers.stock_by_location import StockByLocationSerializer
from apps.reporting.api.serializers.stock_summary import StockSummarySerializer
from apps.reporting.api.serializers.top_moving import TopMovingSerializer
from apps.reporting.api.serializers.warehouse_utilization import WarehouseUtilizationSerializer

__all__ = ["DashboardCompositeSerializer"]


class DashboardCompositeSerializer(serializers.Serializer):
    kpi = KpiSerializer(read_only=True)
    inventory_overview = InventoryOverviewSerializer(read_only=True)
    stock_by_location = StockByLocationSerializer(read_only=True)
    stock_by_category = StockByCategorySerializer(read_only=True)
    low_stock = LowStockSerializer(read_only=True)
    top_moving = TopMovingSerializer(read_only=True)
    purchase_order_summary = PurchaseOrderSummarySerializer(read_only=True)
    stock_summary = StockSummarySerializer(read_only=True)
    recent_activity = RecentActivitySerializer(read_only=True)
    warehouse_utilization = WarehouseUtilizationSerializer(read_only=True)