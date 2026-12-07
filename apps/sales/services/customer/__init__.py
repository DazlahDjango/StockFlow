# apps/sales/services/customer/__init__.py

from apps.sales.services.customer.customer_management import CustomerManagementService
from apps.sales.services.customer.customer_contact import CustomerContactService
from apps.sales.services.customer.customer_validation import CustomerValidationService

__all__ = [
    "CustomerManagementService",
    "CustomerContactService",
    "CustomerValidationService",
]