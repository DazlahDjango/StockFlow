# apps/sales/api/urls.py

from rest_framework.routers import DefaultRouter

from apps.sales.api.views.sales_order import SalesOrderViewSet
from apps.sales.api.views.sales_order_line import SalesOrderLineViewSet
from apps.sales.api.views.order_confirmation import OrderConfirmationViewSet
from apps.sales.api.views.order_approval import OrderApprovalViewSet
from apps.sales.api.views.order_cancellation import OrderCancellationViewSet
from apps.sales.api.views.availability import AvailabilityViewSet
from apps.sales.api.views.reservation import ReservationViewSet
from apps.sales.api.views.fulfilment import FulfilmentViewSet
from apps.sales.api.views.dispatch import DispatchViewSet
from apps.sales.api.views.return_order import ReturnOrderViewSet
from apps.sales.api.views.return_reason import ReturnReasonViewSet
from apps.sales.api.views.customer import CustomerViewSet
from apps.sales.api.views.customer_contact import CustomerContactViewSet
from apps.sales.api.views.sales_policy import SalesPolicyViewSet
from apps.sales.api.views.sales_note import SalesNoteViewSet

__all__ = ["urlpatterns", "sales_urlpatterns"]

router = DefaultRouter(trailing_slash=True)
router.register(r"orders", SalesOrderViewSet, basename="sales-order")
router.register(r"order-lines", SalesOrderLineViewSet, basename="sales-order-line")
router.register(r"order-confirmation", OrderConfirmationViewSet, basename="sales-order-confirmation")
router.register(r"order-approval", OrderApprovalViewSet, basename="sales-order-approval")
router.register(r"order-cancellation", OrderCancellationViewSet, basename="sales-order-cancellation")
router.register(r"availability", AvailabilityViewSet, basename="sales-availability")
router.register(r"reservations", ReservationViewSet, basename="sales-reservation")
router.register(r"fulfilments", FulfilmentViewSet, basename="sales-fulfilment")
router.register(r"dispatches", DispatchViewSet, basename="sales-dispatch")
router.register(r"returns", ReturnOrderViewSet, basename="sales-return")
router.register(r"return-reasons", ReturnReasonViewSet, basename="sales-return-reason")
router.register(r"customers", CustomerViewSet, basename="sales-customer")
router.register(r"customer-contacts", CustomerContactViewSet, basename="sales-customer-contact")
router.register(r"policies", SalesPolicyViewSet, basename="sales-policy")
router.register(r"notes", SalesNoteViewSet, basename="sales-note")

sales_urlpatterns = router.urls
urlpatterns = sales_urlpatterns