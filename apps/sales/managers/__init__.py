# apps/sales/managers/__init__.py

from apps.sales.managers.base import SalesManager, SalesTenantManager, SoftDeleteSalesManager
from apps.sales.managers.sales_order import SalesOrderManager
from apps.sales.managers.sales_order_line import SalesOrderLineManager
from apps.sales.managers.reservation import ReservationManager
from apps.sales.managers.fulfilment import FulfilmentManager
from apps.sales.managers.dispatch import DispatchManager
from apps.sales.managers.cancellation import CancellationManager
from apps.sales.managers.return_order import ReturnOrderManager
from apps.sales.managers.return_order_line import ReturnOrderLineManager
from apps.sales.managers.customer import CustomerManager
from apps.sales.managers.customer_contact import CustomerContactManager
from apps.sales.managers.sales_policy import SalesPolicyManager
from apps.sales.managers.sales_note import SalesNoteManager

__all__ = [
    "SalesManager",
    "SalesTenantManager",
    "SoftDeleteSalesManager",
    "SalesOrderManager",
    "SalesOrderLineManager",
    "ReservationManager",
    "FulfilmentManager",
    "DispatchManager",
    "CancellationManager",
    "ReturnOrderManager",
    "ReturnOrderLineManager",
    "CustomerManager",
    "CustomerContactManager",
    "SalesPolicyManager",
]