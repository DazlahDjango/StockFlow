# apps/sales/api/views/__init__.py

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

__all__ = [
    "SalesOrderViewSet",
    "SalesOrderLineViewSet",
    "OrderConfirmationViewSet",
    "OrderApprovalViewSet",
    "OrderCancellationViewSet",
    "AvailabilityViewSet",
    "ReservationViewSet",
    "FulfilmentViewSet",
    "DispatchViewSet",
    "ReturnOrderViewSet",
    "ReturnReasonViewSet",
    "CustomerViewSet",
    "CustomerContactViewSet",
    "SalesPolicyViewSet",
    "SalesNoteViewSet",
]