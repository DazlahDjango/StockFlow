from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.inventory.api.views import BalanceExplanationView, MovementHistoryView, MovementReferenceViewSet, ReconciliationView, StockAdjustmentViewSet, StockBalanceViewSet, StockCountViewSet, StockLookupView, StockMovementReasonViewSet, StockMovementViewSet, StockReservationViewSet, StockTransferViewSet

__all__ = ["urlpatterns"]

router = DefaultRouter()
router.register(r"reasons", StockMovementReasonViewSet, basename="inventory-reason")
router.register(r"movements", StockMovementViewSet, basename="inventory-movement")
router.register(r"balances", StockBalanceViewSet, basename="inventory-balance")
router.register(r"reservations", StockReservationViewSet, basename="inventory-reservation")
router.register(r"transfers", StockTransferViewSet, basename="inventory-transfer")
router.register(r"adjustments", StockAdjustmentViewSet, basename="inventory-adjustment")
router.register(r"counts", StockCountViewSet, basename="inventory-count")
router.register(r"references", MovementReferenceViewSet, basename="inventory-reference")

urlpatterns = [
    path("lookup/", StockLookupView.as_view(), name="inventory-lookup"),
    path("history/", MovementHistoryView.as_view(), name="inventory-history"),
    path("explanation/", BalanceExplanationView.as_view(), name="inventory-explanation"),
    path("reconciliation/", ReconciliationView.as_view(), name="inventory-reconciliation"),
    path("", include(router.urls)),
]